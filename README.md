# korean-humanizer

번역투나 AI투로 굳은 한국어를, **내용은 그대로 두고**, 한국 작가가 처음부터 쓴 듯한 문장으로 다시 쓰는 에이전트 스킬입니다. 유튜브 대본, 다큐 내레이션, 광고 카피, 드라마 대사, 강연 원고, 설교, 에세이, 앱 UI, 영한 번역문까지 같은 절차로 다룹니다.

조금씩 고치면 번역투가 남습니다. 장르에 맞는 페르소나를 입혀 처음부터 다시 쓰는 편이 효과가 있습니다.

## 무엇을 해결하나요

모델이 쓴 한국어, 영어를 직역한 한국어는 문법에는 맞는데 말이 어색합니다. "기록에는 ~라고 전합니다", "고백은 정직합니다", "~하는 자리입니다", "중요한 것은 ~입니다", "다양한 상황에서 효과적인" 같은 문장이 대표적입니다.

이 스킬은 그런 문장을 검사만 하지 않습니다. 사실과 인용은 고정한 채, 그 장르의 한국 작가가 처음부터 쓴 글로 다시 씁니다.

## 핵심 원칙

1. **다듬기가 아니라 페르소나 재집필입니다.** 단어를 살짝 바꾸는 교정이 아닙니다. 장르 페르소나를 입힌 뒤 문장을 새로 씁니다.
2. **내용은 고정합니다.** 사실, 숫자, 고유명사, 인용, 법률·의학 용어는 바꾸지 않습니다. 자연스러움을 위해 사실을 보태거나 빼지 않습니다.
3. **장르에 맞게 말투를 고릅니다.** 다큐 내레이션과 쇼츠, UI 문구는 호흡이 다릅니다. 장르를 모르면 원문을 보고 추론합니다.
4. **강도를 고를 수 있습니다.** 기본은 자연화입니다.

## 빠른 시작

1. 아래 [설치](#설치와-활용)대로 스킬 폴더를 복사하거나 심링크합니다.
2. 규칙집 [DaleSeo/korean-skills](https://github.com/DaleSeo/korean-skills)를 작업 폴더에 clone합니다. 체크리스트로만 쓰고, 그 문장을 복사하지 않습니다.
3. 에이전트에게 원고와 강도를 넘깁니다.

```text
이 대본을 korean-humanizer 스킬로 다시 써 줘.
장르는 유튜브 토크, 강도는 자연화.
사실과 숫자는 그대로 두고, 번역투만 걷어 줘.
사용자가 짚은 문장: "오늘은 생산성에 대해 알아보겠습니다."
```

4. 선택적으로 정적 검사를 먼저 돌립니다.

```bash
python skills/korean-humanizer/scripts/lint_ko.py 원고.md
```

## 강도 옵션

| 강도 | 언제 쓰나 | 얼마나 고치나 |
|---|---|---|
| 최소 교정 | 말투는 이미 맞고, 번역투만 거슬릴 때 | 격식과 용어, 문장 길이는 유지합니다. 번역투와 명백한 AI투만 고칩니다. |
| 자연화 (기본) | 대부분의 원고 | 페르소나로 문장을 새로 쓰되, 원문의 온도와 길이를 크게 흔들지 않습니다. |
| 전면 재집필 | 번역투가 뼈대까지 배었거나, 문학적인 내레이션이 필요할 때 | 구성과 내용은 유지한 채, 호흡과 어미까지 처음부터 다시 씁니다. |

강도를 올려도 내용 고정 규칙은 풀리지 않습니다. 호출할 때 강도를 명시하지 않으면 자연화로 합니다.

```text
이 UI 문구는 최소 교정으로 다듬어 줘. 버튼 이름과 기능명은 그대로.
```

```text
이 다큐 대본은 전면 재집필로 다시 써 줘. 문단 수와 인용은 유지하고, 귀로 듣고 바로 알아듣게 해 줘.
```

## 장르별 호출 예시

페르소나 전체는 [`skills/korean-humanizer/references/personas.md`](skills/korean-humanizer/references/personas.md)에 있습니다.

**다큐·교양 내레이션**

```text
다큐 내레이션이야. korean-humanizer로 전면 재집필해 줘.
인용과 연도는 그대로, 출처를 주어로 세운 문장과 "~하는 자리입니다"를 특히 봐 줘.
```

**유튜브 토크·쇼츠**

```text
쇼츠 대본이야. 구어 존댓말로 자연화해 줘.
첫 두 문장에서 훅이 들어오게, "오늘은 ~에 대해 알아보겠습니다"는 쓰지 마.
```

**광고·마케팅 카피**

```text
이 랜딩 카피를 광고 톤으로 자연화해 줘.
"혁신적인", "여정" 같은 빈 수식은 빼고, 숫자와 제품명은 그대로 둬.
```

**제품·앱 UI**

```text
오류 메시지와 버튼 문구야. 최소 교정으로 다듬어 줘.
글자 수는 각 줄 주석의 한도를 넘기지 말고, 기능명은 바꾸지 마.
```

**영한 번역문**

```text
영문 구조를 따라간 초고야. 같은 뜻을 한국어 어순으로 다시 써 줘.
고유명사와 인용, 수치는 고정이야.
```

일반 채팅 창이라면 [`skills/korean-humanizer/references/persona-brief.md`](skills/korean-humanizer/references/persona-brief.md)의 `{{자리표시}}`를 채운 뒤 통째로 붙여 넣으면 됩니다.

## 설치와 활용

저장소를 clone한 뒤, 스킬 폴더 `skills/korean-humanizer/`를 에이전트가 읽는 위치에 복사하거나 심링크합니다. 폴더 이름과 `SKILL.md`의 `name`은 `korean-humanizer`입니다.

```bash
git clone https://github.com/lionandthelab/korean-humanizer.git
```

### Claude Code

사용자 전역:

```bash
mkdir -p ~/.claude/skills
ln -s /절대경로/korean-humanizer/skills/korean-humanizer ~/.claude/skills/korean-humanizer
```

프로젝트 한정:

```bash
mkdir -p .claude/skills
ln -s /절대경로/korean-humanizer/skills/korean-humanizer .claude/skills/korean-humanizer
```

`/korean-humanizer`로 부르거나, 대본을 다듬어 달라고 하면 description을 보고 자동으로 집습니다.

### Codex

공식 위치는 사용자 `~/.agents/skills/`, 프로젝트 `.agents/skills/`입니다. 심링크를 지원합니다.

```bash
mkdir -p ~/.agents/skills
ln -s /절대경로/korean-humanizer/skills/korean-humanizer ~/.agents/skills/korean-humanizer
```

```bash
mkdir -p .agents/skills
ln -s /절대경로/korean-humanizer/skills/korean-humanizer .agents/skills/korean-humanizer
```

일부 환경은 `~/.codex/skills/`도 봅니다. 쓰는 버전의 문서를 확인하세요. Codex에서는 `$korean-humanizer`로 부르거나 `/skills`에서 고릅니다.

### Cursor와 그 밖의 에이전트

`skills/korean-humanizer/SKILL.md`를 프로젝트 규칙, 커스텀 지시, 또는 대화에 첨부합니다. `references/` 문서는 같은 폴더에 두어, 스킬이 필요할 때 열 수 있게 합니다. Cursor 스킬로 저장할 때도 frontmatter의 `name`과 `description`을 그대로 쓰면 됩니다.

### 일반 LLM 채팅

스킬 파일을 설치할 수 없으면 [`persona-brief.md`](skills/korean-humanizer/references/persona-brief.md)를 채워 붙여 넣습니다. 장르 한 줄은 [`personas.md`](skills/korean-humanizer/references/personas.md)에서 복사합니다.

## 전제 규칙집: DaleSeo/korean-skills

맞춤법, 번역투 패턴, 문체 대조는 [DaleSeo/korean-skills](https://github.com/DaleSeo/korean-skills)를 체크리스트로 씁니다. 이 저장소는 그 문장을 복사하지 않습니다.

```bash
git clone https://github.com/DaleSeo/korean-skills.git
```

작업 폴더에 이미 clone되어 있으면 다시 받지 않습니다. `skills/humanizer`, `grammar-checker`, `style-guide`를 대조하세요. 라이선스는 MIT이며, 저작권은 Dale Seo님께 있습니다.

## 정적 검사 스크립트

`skills/korean-humanizer/scripts/lint_ko.py`는 흔한 번역투와 AI 상투어를 정규식으로 찾아 줄 번호를 보여 줍니다. 외부 의존성은 없습니다. **후보를 보여 줄 뿐, 오류 판정은 하지 않습니다.** "그는", 문맥상 필요한 "들"처럼 자연스러운 말도 때로는 걸립니다. 표시된 줄을 보고 사람이, 또는 스킬의 검수 단계에서 판단합니다.

```bash
# 한 파일
python skills/korean-humanizer/scripts/lint_ko.py 원고.md

# 여러 파일, JSON 출력
python skills/korean-humanizer/scripts/lint_ko.py 초고.md 수정본.md --json

# 한국식 이름 뒤 조사에 '이'가 맞게 붙었는지 검사 (서현이는, 서현이의 / 민서는)
python skills/korean-humanizer/scripts/lint_ko.py 원고.md --names 서현,예린,민서

# 내장 샘플로 동작 확인
python skills/korean-humanizer/scripts/lint_ko.py --self-test
```

잡는 유형의 예: 이중 피동, "~에 대해/있어서/통해", "가지고 있다",  복수 "들", "그녀/그것은", "~할 수 있다", AI 상투어, 명사형 끝맺음, "중요한 것은", "~이 아니라 ~입니다", 출처 주어, 세 개 나열, 과장된 맺음. `--names`를 주면 받침 이름 뒤 조사에 '이'가 빠진 곳도 표시합니다.

## 전후 미리보기

더 많은 쌍은 [`references/examples.md`](skills/korean-humanizer/references/examples.md)에 있습니다.

**다큐 내레이션**

> 전: 빚이 산을 이룬 해도 있었고, 시 연감에는 교통사고로 죽을 뻔한 일이 두 번 있었다고 전합니다.
> 후: 빚더미에 앉은 해도 있었고, 자동차 사고로 죽을 고비를 두 번이나 넘겼다고 합니다.

> 전: 다만 회고록의 고백은 정직합니다.
> 후: 그런데 그는 회고록에서 자신을 봐주지 않습니다.

**유튜브 토크**

> 전: 오늘은 생산성에 대해 알아보겠습니다. 더 빠르고, 더 체계적이고, 더 스마트한 방법을 공유할 수 있습니다.
> 후: 할 일 앱을 세 개나 켜 놓고도, 저녁이면 처음 적었던 한 줄을 못 지운 적 있으시죠. 오늘은 그 한 줄만 끝내는 법을 해 볼게요.

**제품 UI**

> 전: 변경 사항이 저장되어지지 않았습니다. 다시 시도해 주시기 바랍니다.
> 후: 저장하지 못했습니다. 다시 시도해 주세요.

## 다른 원고에 적용할 때

- **고정 목록을 먼저 뽑습니다.** 사실, 숫자, 고유명사, 인용, 법·의학 용어, 단정하지 않기로 한 대목을 적어 두고 재집필 전후에 대조합니다.
- **사용자가 짚은 문장은 패턴에 더합니다.** 같은 버릇이 본문 다른 곳에도 없는지 찾아 함께 고칩니다.
- **부수물을 같이 맞춥니다.** 자막, 샷리스트, 타임코드, 슬라이드, 버튼 라벨처럼 본문에 묶인 문구가 있으면 새 문장과 길이에 맞춰 고칩니다. 낭독용이면 글자 수가 바뀐 만큼 길이도 다시 셈합니다.
- **장르가 섞이면 주된 매체를 고릅니다.** 영상용 대본이면 낭독 쪽 페르소나를 우선합니다.

## 저장소 구성

```text
korean-humanizer/
├── LICENSE
├── README.md
└── skills/korean-humanizer/
    ├── SKILL.md
    ├── references/
    │   ├── persona-brief.md
    │   ├── personas.md
    │   ├── patterns.md
    │   └── examples.md
    └── scripts/
        └── lint_ko.py
```

## 라이선스

이 저장소는 [MIT License](LICENSE)입니다. 저작권자는 Lionandthelab Inc.입니다.

번역투 검수의 전제 규칙집으로 [DaleSeo/korean-skills](https://github.com/DaleSeo/korean-skills)를 참조합니다. 그 저장소 역시 MIT이며, 저작권은 Dale Seo님께 있습니다. 이 저장소는 그 문장을 포함하지 않고 링크와 참조만 합니다.
