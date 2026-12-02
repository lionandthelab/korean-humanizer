#!/usr/bin/env python3
"""한국어 원고에서 흔한 번역투·AI투 후보를 줄 번호와 함께 표시한다.

의존성 없이 표준 라이브러리만 쓴다. 표시된 줄은 후보일 뿐이며,
문맥에 맞으면 남겨 두어도 된다. 의미 판단은 이 스크립트가 하지 않는다.

사용:
  python lint_ko.py 원고.md
  python lint_ko.py 원고.md --json
  python lint_ko.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Pattern:
    code: str
    title: str
    regex: re.Pattern[str]
    hint: str


# '들'이 다음 한글(만들기, 들이다 등)의 일부면 잡지 않는다.
_DEUL = re.compile(
    r"([가-힣]{1,12}들(?=(?:은|이|을|를|의|에게|께|과|와|도|만|까지|부터|처럼|보다|로|으로)?(?:\s|[.,!?…\"'”’)\]]|$)))"
)

PATTERNS: list[Pattern] = [
    Pattern(
        "double_passive",
        "이중 피동",
        re.compile(r"(되어지|되어져|보여지|보여져|열려지|쓰여지|바뀌어지)"),
        "'되어지다', '보여지다'처럼 피동이 겹치면 단일한 능동·피동으로 줄여 보세요.",
    ),
    Pattern(
        "about_through",
        "~에 대해/있어서/통해",
        re.compile(r"(에 대해(서)?|에 있어서|을 통해|를 통해)"),
        "전치사처럼 붙은 말을 빼고, 동사에 목적어를 바로 붙여 보세요.",
    ),
    Pattern(
        "have_gada",
        "가지다/갖다 직역",
        re.compile(r"(가지고 있|갖고 있|가질 수 있)"),
        "'있다', '이다', 또는 구체 동사로 바꿀 수 있는지 보세요.",
    ),
    Pattern(
        "plural_deul",
        "복수 '들' 남용 후보",
        _DEUL,
        "복수가 이미 보이면 '들'을 빼도 되는지 보세요. 필요한 강조면 남겨 두세요.",
    ),
    Pattern(
        "pronoun",
        "그녀 / 그것은 / 이것이 / 그를",
        re.compile(r"(그녀는|그녀가|그녀를|그녀도|그녀의|그녀는|그것은|그것이 |이것을 |이것은|이것이 |그를 )"),
        "'그녀', '그것은', '이것이', '그를'은 번역투로 남기 쉽습니다. 이름을 쓰거나 주어를 생략해 보세요. 한 사람만 따라가는 문장의 '그는'은 자연스러울 수 있어 자동 검사에서는 건너뜁니다.",
    ),
    Pattern(
        "cando",
        "~할 수 있다 남발 후보",
        re.compile(r"(할 수 있|하실 수 있|될 수 있|을 수 있|를 수 있)"),
        "기능·권유·가능성을 구분해, 더 짧은 동사로 바꿀 수 있는지 보세요.",
    ),
    Pattern(
        "ai_cliche",
        "AI 상투어·빈 수식",
        re.compile(
            r"(매우|다양한|효과적인|혁신적인|최적의|핵심적인|탁월한|더욱|"
            r"결론적으로|인사이트|가치 있는|중요한 것은|잊지 못할|"
            r"새로운 여정|모든 것을 바꾸)"
        ),
        "빈 수식을 빼거나, 구체적인 사실 하나로 바꿔 보세요.",
    ),
    Pattern(
        "noun_ending",
        "명사형 끝맺음",
        re.compile(
            r"([가-힣]+는 자리입니다|[가-힣]+는 순간입니다|[가-힣]+는 것입니다|[가-힣]+는 셈입니다|"
            r"다는 것이다|라는 것이다|는 것이다|다는 것입니다)"
        ),
        "명사로 멈추지 말고 동사로 끝내 보세요. 평어체 '~는 것이다'도 같은 버릇입니다.",
    ),
    Pattern(
        "what_matters",
        "'중요한 것은' 구문",
        re.compile(r"중요한 것은"),
        "평서문으로 풀어 보세요. 예: '눈여겨볼 건 ~입니다'.",
    ),
    Pattern(
        "not_but",
        "'~이 아니라 ~' 대구",
        re.compile(r"(이 아니라|가 아니라).{0,24}(이었습니다|였습니다|입니다)"),
        "not A but B 뼈대를 평서문으로 풀어 보세요.",
    ),
    Pattern(
        "source_subject",
        "출처 주어 후보",
        re.compile(
            r"(에는.{0,60}전합니다|에 따르면|기록에는|연감에는|보고서에 따르면|"
            r"(?:경전|복음서|성경|기록|연감|보고서|책|글|문헌|논문|기사|연구|옛글)"
            r"(?:는|은|에는|에서는).{0,60}(?:말합니다|말한다|전합니다|전한다|적습니다|적는다)|"
            r"(?<![래께])서(?:는|은).{0,60}(?:말합니다|말한다|전합니다|전한다))"
        ),
        "문헌·기관을 주어로 세우지 말고, 사람 주어나 '~고 합니다', '~에서는'으로 풀어 보세요.",
    ),
    Pattern(
        "triple_list",
        "세 개 나열 후보",
        re.compile(
            r"(더 [가-힣]+고,\s*더 [가-힣]+고,\s*더 [가-힣]+|"
            r"[가-힣]+하고,\s*[가-힣]+하고,\s*[가-힣]+하는)"
        ),
        "비슷한 말을 셋 모았다면 핵심 하나나 서로 다른 사실 둘만 남겨 보세요.",
    ),
    Pattern(
        "char_count_narration",
        "'N 글자만 쳐서/보냈다' 글자 수 세기 서술",
        re.compile(
            r"((?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|\d+) ?(?:글자|자)(?:만|뿐|밖에)?\s*(?:만\s*)?"
            r"(?:쳐|쳤|치고|써|썼|적어|적었|보내|보냈|답했|남겼|찍어|찍었|눌러)|"
            r"(?:쳐|써|적어|보내|남겨)[^.!?\n]{0,8}(?:한|두|세|네|다섯|여섯|\d+) ?글자(?:만|뿐|밖에))"
        ),
        "글자 수를 세어 말하는 건 영어식 서술입니다. '한마디만 보냈다', '짧게 답했다', ''아직요.' 그게 답의 전부였다'처럼 풀고, 세어 말했다면 실제 글자 수와 맞는지 확인하세요.",
    ),
    Pattern(
        "grand_close",
        "과장된 맺음 후보",
        re.compile(r"(여정이 시작됩니다|모든 것이 달라집니다|잊지 못할 순간|새로운 시작입니다)"),
        "평범한 다음 행동이나, 앞에서 이미 한 말로 닫아 보세요.",
    ),
]


@dataclass
class Hit:
    line: int
    column: int
    code: str
    title: str
    match: str
    excerpt: str
    hint: str


def lint_text(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for i, line in enumerate(text.splitlines(), start=1):
        for pat in PATTERNS:
            for m in pat.regex.finditer(line):
                excerpt = line.strip()
                if len(excerpt) > 160:
                    excerpt = excerpt[:157] + "..."
                hits.append(
                    Hit(
                        line=i,
                        column=m.start() + 1,
                        code=pat.code,
                        title=pat.title,
                        match=m.group(0),
                        excerpt=excerpt,
                        hint=pat.hint,
                    )
                )
    hits.extend(lint_char_counts(text))
    hits.sort(key=lambda h: (h.line, h.column))
    return hits


_NUM_WORDS = {"한": 1, "두": 2, "세": 3, "네": 4, "다섯": 5, "여섯": 6, "일곱": 7, "여덟": 8, "아홉": 9, "열": 10}
_QUOTED_COUNT = re.compile(
    r"['\u2018\u201c\"]([^'\u2019\u201d\"]{1,12})['\u2019\u201d\"][^.!?\n]{0,14}?"
    r"(한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|\d+) ?글자"
)


def lint_char_counts(text: str) -> list[Hit]:
    """따옴표 속 말 바로 뒤에 'N 글자'라고 쓴 곳의 N이 실제 글자 수(공백·부호 제외)와 맞는지 본다."""
    hits: list[Hit] = []
    for i, line in enumerate(text.splitlines(), start=1):
        for m in _QUOTED_COUNT.finditer(line):
            quoted = re.sub(r"[^가-힣A-Za-z0-9]", "", m.group(1))
            said = m.group(2)
            n = int(said) if said.isdigit() else _NUM_WORDS.get(said, -1)
            if n != len(quoted):
                excerpt = line.strip()
                if len(excerpt) > 160:
                    excerpt = excerpt[:157] + "..."
                hits.append(Hit(i, m.start() + 1, "char_count_mismatch", "말한 글자 수가 실제와 다름", m.group(0), excerpt,
                                f"'{m.group(1)}'은 {len(quoted)}글자입니다. 글자 수를 세어 말하는 서술 자체를 줄이는 편이 낫습니다(patterns.md 25번)."))
    return hits


NAME_PARTICLES = ("에게서", "에게", "한테서", "한테", "처럼", "보다", "까지", "부터", "은", "을", "의", "과", "도", "만")


def has_batchim(ch: str) -> bool:
    """한글 음절의 마지막 글자에 받침이 있으면 True."""
    code = ord(ch)
    return 0xAC00 <= code <= 0xD7A3 and (code - 0xAC00) % 28 != 0


def lint_names(text: str, names: list[str]) -> list[Hit]:
    """이름 조사 후보. 받침으로 끝나는 이름은 조사 앞에 '이'가 붙어야 한다(서현이는, 서현이의).

    받침이 없는 이름 뒤에 '이는/이가/이의'가 붙은 곳도 표시한다(민서이는).
    호격(서현아), 씨(예린 씨), 조사 없는 이름(하은 엄마)은 건드리지 않는다.
    """
    hits: list[Hit] = []
    part = "|".join(sorted(NAME_PARTICLES, key=len, reverse=True))
    for name in names:
        name = name.strip()
        if len(name) < 2:
            continue
        if has_batchim(name[-1]):
            pats = [
                (re.compile(re.escape(name) + "(?:" + part + ")(?![가-힣])"), "이를 붙여 쓴다"),
                (re.compile(re.escape(name) + "이(?=[ \\t]|$)"), "주격은 '이가'로 쓴다"),
            ]
            title = "받침 이름 뒤 조사에 '이'가 빠짐"
        else:
            pats = [(re.compile(re.escape(name) + "이(?:는|가|의|를|도|만|와|에게|한테)(?![가-힣])"), "받침이 없는 이름에는 '이'를 붙이지 않는다")]
            title = "받침 없는 이름에 '이'가 붙음"
        for i, line in enumerate(text.splitlines(), start=1):
            for rx, how in pats:
                for m in rx.finditer(line):
                    excerpt = line.strip()
                    if len(excerpt) > 160:
                        excerpt = excerpt[:157] + "..."
                    hits.append(Hit(i, m.start() + 1, "name_particle", title, m.group(0), excerpt,
                                    f"{name}: {how}. 외국·옛 인물 이름과 어른 호칭은 예외."))
    hits.sort(key=lambda h: (h.line, h.column))
    return hits


def format_text(hits: list[Hit], path: str) -> str:
    if not hits:
        return f"{path}: 표시할 후보가 없습니다."
    out = [f"{path}: 후보 {len(hits)}건"]
    for h in hits:
        out.append(
            f"  {h.line}:{h.column}  [{h.code}] {h.title}  «{h.match}»\n"
            f"         {h.excerpt}\n"
            f"         → {h.hint}"
        )
    return "\n".join(out)


SAMPLE = """오늘은 생산성에 대해 알아보겠습니다.
결과는 화면에 보여지게 됩니다.
이 제품은 세 가지 기능을 가지고 있습니다.
사용자들은 설정들을 변경할 수 있습니다.
그녀는 문을 열었습니다. 그것은 첫 결정이었습니다.
매우 다양한 상황에서 효과적인 결과를 제공합니다.
둘은 내일 일을 나누는 자리입니다.
중요한 것은, 그 다음 손입니다.
속도가 문제가 아니라, 방향이었습니다.
시 연감에는 그해 공장이 두 번 문을 닫았다고 전합니다.
그 책은 이 자리를 아무에게나 선물로 준다고 말한다.
좋은 생각은 좋은 일을 끌어온다는 것이다.
손 하나가 그를 붙잡았습니다.
더 빠르고, 더 안전하고, 더 스마트한 경험을 선사합니다.
이제, 당신의 새로운 여정이 시작됩니다.
민서는 '아직요', 두 글자만 쳐서 보냈다.
"""

EXPECTED_CODES = {
    "about_through",
    "double_passive",
    "have_gada",
    "plural_deul",
    "pronoun",
    "cando",
    "ai_cliche",
    "noun_ending",
    "what_matters",
    "not_but",
    "source_subject",
    "triple_list",
    "grand_close",
    "char_count_narration",
    "char_count_mismatch",
}


def self_test() -> int:
    hits = lint_text(SAMPLE)
    found = {h.code for h in hits}
    missing = sorted(EXPECTED_CODES - found)
    if missing:
        print("self-test 실패. 잡히지 않은 유형:", ", ".join(missing), file=sys.stderr)
        print(format_text(hits, "<sample>"))
        return 1
    # '만들기' 안의 '들'은 잡히면 안 된다.
    false = lint_text("천구백이십 년대에 기계를 만들기 시작했습니다.")
    deul_false = [h for h in false if h.code == "plural_deul"]
    if deul_false:
        print("self-test 실패. '만들기'를 복수 '들'로 오인했습니다.", file=sys.stderr)
        return 1
    # 확장한 출처 주어, 평어체 명사 끝맺음, '그를'이 샘플에서 잡혀야 한다.
    needed = {
        ("source_subject", "그 책은"),
        ("noun_ending", "다는 것이다"),
        ("pronoun", "그를 "),
    }
    found_pairs = {(h.code, h.match) for h in hits}
    # match may be longer than the hint stem; accept startswith
    missing_extra = []
    for code, stem in needed:
        if not any(h.code == code and h.match.startswith(stem.rstrip()) or (h.code == code and stem in (h.match + h.excerpt)) for h in hits):
            # simpler: any hit of that code whose match or excerpt contains the stem
            if not any(h.code == code and stem in (h.match + " " + h.excerpt) for h in hits):
                missing_extra.append(f"{code}:{stem}")
    if missing_extra:
        print("self-test 실패. 확장 유형이 샘플에서 안 잡혔습니다:", ", ".join(missing_extra), file=sys.stderr)
        print(format_text(hits, "<sample>"))
        return 1
    # 이름 조사: 받침 이름은 '이'가 붙어야 하고, 받침 없는 이름에는 붙지 않는다.
    bad = lint_names("서현의 바구니. 예린은 노트를 폈다. 예린이 물었다. 민서이는 웃었다.", ["서현", "예린", "민서"])
    good = lint_names("서현이의 바구니. 예린이는 노트를 폈다. 예린이가 물었다. 민서는 웃었다. 서현아, 예린 씨, 하은 엄마.", ["서현", "예린", "민서", "하은"])
    if len(bad) != 4 or good:
        print(f"self-test 실패. 이름 조사 검사가 어긋났습니다. 잘못된 문장 {len(bad)}/4건, 맞는 문장 {len(good)}/0건.", file=sys.stderr)
        return 1
    print(f"self-test 통과. 샘플 {len(SAMPLE.splitlines())}줄에서 후보 {len(hits)}건.")
    shown: set[str] = set()
    for h in hits:
        if h.code in shown:
            continue
        shown.add(h.code)
        print(f"  {h.line}:{h.column} [{h.code}] «{h.match}»")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="한국어 원고의 번역투·AI투 후보를 줄 번호와 함께 표시합니다."
    )
    parser.add_argument("paths", nargs="*", help="검사할 텍스트 파일")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    parser.add_argument("--names", default="", help="쉼표로 구분한 한국식 이름(예: 서현,유진,민서). 이름 뒤 조사에 '이'가 맞게 붙었는지 검사")
    parser.add_argument("--self-test", action="store_true", help="내장 샘플로 동작을 확인")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    if not args.paths:
        parser.print_help()
        return 2

    all_hits: list[dict] = []
    any_missing = False
    texts_out: list[str] = []
    for raw in args.paths:
        path = Path(raw)
        if not path.is_file():
            print(f"파일이 없습니다: {path}", file=sys.stderr)
            any_missing = True
            continue
        body = path.read_text(encoding="utf-8")
        hits = lint_text(body)
        if args.names:
            hits = sorted(hits + lint_names(body, args.names.split(",")), key=lambda h: (h.line, h.column))
        if args.json:
            for h in hits:
                row = asdict(h)
                row["file"] = str(path)
                all_hits.append(row)
        else:
            texts_out.append(format_text(hits, str(path)))

    if args.json:
        json.dump(all_hits, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print("\n\n".join(texts_out))

    return 1 if any_missing else 0


if __name__ == "__main__":
    sys.exit(main())
