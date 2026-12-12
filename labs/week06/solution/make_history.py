"""6주차 git bisect 실습용 저장소를 만든다 (강사용). 자료 버전: 0.3.0

실행: python make_history.py <만들 폴더>
결과: 커밋 16개, 태그 v1.0(6번째 커밋, 정상 동작 확인 버전).
학생 배포용 stock_history.bundle은 이 저장소에서 `git bundle create`로 만든 것이다.
결함은 9번째 커밋에서 들어온다. 학생에게 이 파일을 배포하지 않는다.
"""
import os
import subprocess
import sys
from pathlib import Path

BASE = '''"""재고 집계기."""


def parse_line(line):
    code, kind, quantity = line.strip().split(",")
    return code, kind, int(quantity)


def apply(lines):
    stock = {}
    for line in lines:
        code, kind, quantity = parse_line(line)
        if kind == "IN":
            stock[code] = stock.get(code, 0) + quantity
        else:
            stock[code] = stock.get(code, 0) - quantity
    return stock
'''

README_1 = "# 재고 집계기\n\n입출고 기록을 읽어 품목별 순증감을 계산한다.\n"
README_2 = README_1 + "\n## 사용법\n\n    python stock.py data.csv\n\n한 줄 형식: `품목코드,IN 또는 OUT,수량`\n"
README_3 = README_2.replace("python stock.py data.csv", "python stock.py mon.csv tue.csv") + "\n파일을 여러 개 주면 파일마다 따로 집계한다. `#`으로 시작하는 줄과 빈 줄은 무시한다.\n"

# (커밋 메시지, stock.py에 적용할 (이전, 이후) 치환 목록, README 내용 또는 None, 태그 또는 None)
STEPS = [
    ("재고 집계 기본 기능", [], None, None),
    ("보고서 출력 함수 추가", [(
        "    return stock\n",
        "    return stock\n\n\ndef report(stock):\n    lines = []\n    for code in stock:\n"
        "        lines.append(f\"{code}: {stock[code]:+d}\")\n    return \"\\n\".join(lines)\n",
    )], None, None),
    ("README 추가", [], README_1, None),
    ("빈 줄 무시", [(
        "    for line in lines:\n        code, kind",
        "    for line in lines:\n        if not line.strip():\n            continue\n        code, kind",
    )], None, None),
    ("주석 줄 무시", [(
        "        if not line.strip():\n",
        "        if not line.strip() or line.startswith(\"#\"):\n",
    )], None, None),
    ("IN, OUT이 아닌 구분은 거부", [(
        "        else:\n            stock[code] = stock.get(code, 0) - quantity\n",
        "        elif kind == \"OUT\":\n            stock[code] = stock.get(code, 0) - quantity\n"
        "        else:\n            raise ValueError(f\"알 수 없는 구분: {kind}\")\n",
    )], None, "v1.0"),
    ("명령행 실행 추가", [
        ('"""재고 집계기."""\n', '"""재고 집계기."""\nimport sys\n'),
        ("    return \"\\n\".join(lines)\n",
         "    return \"\\n\".join(lines)\n\n\ndef main(path):\n    with open(path, encoding=\"utf-8\") as source:\n"
         "        stock = apply(source.readlines())\n    print(report(stock))\n\n\n"
         "if __name__ == \"__main__\":\n    main(sys.argv[1])\n"),
    ], None, None),
    ("README에 사용법 추가", [], README_2, None),
    ("이월 재고를 넘겨받을 수 있게 stock 인자 추가", [(
        "def apply(lines):\n    stock = {}\n",
        "def apply(lines, stock={}):\n",
    )], None, None),
    ("보고서를 품목 코드순으로 정렬", [(
        "    for code in stock:\n", "    for code in sorted(stock):\n",
    )], None, None),
    ("수량 1 미만 거부", [(
        "    return code, kind, int(quantity)\n",
        "    quantity = int(quantity)\n    if quantity < 1:\n"
        "        raise ValueError(f\"수량은 1 이상이어야 한다: {quantity}\")\n    return code, kind, quantity\n",
    )], None, None),
    ("여러 파일을 차례로 집계", [
        ("def main(path):\n    with open(path, encoding=\"utf-8\") as source:\n"
         "        stock = apply(source.readlines())\n    print(report(stock))\n",
         "def main(paths):\n    for path in paths:\n        with open(path, encoding=\"utf-8\") as source:\n"
         "            stock = apply(source.readlines())\n        print(f\"== {path}\")\n        print(report(stock))\n"),
        ("    main(sys.argv[1])\n", "    main(sys.argv[1:])\n"),
    ], None, None),
    ("docstring 추가", [
        ('"""재고 집계기."""\n',
         '"""재고 집계기 - 6주차 실습용 시작 코드.\n\n자료 버전: 0.3.0\n'
         '실행: python stock.py data/mon.csv data/tue.csv data/wed.csv\n\n'
         '파일마다 그날의 입출고만 집계해 품목별 순증감을 출력한다.\n"""\n'),
        ("def parse_line(line):\n", "def parse_line(line):\n    \"\"\"'품목코드,구분,수량' 한 줄을 (코드, 구분, 수량)으로 바꾼다.\"\"\"\n"),
        ("def apply(lines, stock={}):\n",
         "def apply(lines, stock={}):\n    \"\"\"입출고 줄들을 반영한 품목별 수량을 반환한다.\n\n"
         "    stock을 주면 그 재고에 이어서 집계하고, 주지 않으면 빈 재고에서 시작한다.\n    \"\"\"\n"),
        ("def report(stock):\n", "def report(stock):\n    \"\"\"품목 코드순으로 '코드: 증감'을 한 줄씩 만든다.\"\"\"\n"),
    ], None, None),
    ("타입 힌트 추가", [
        ("def parse_line(line):\n", "def parse_line(line: str) -> tuple[str, str, int]:\n"),
        ("    code, kind, quantity = line.strip().split(\",\")\n    quantity = int(quantity)\n",
         "    code, kind, text = line.strip().split(\",\")\n    quantity = int(text)\n"),
        ("def apply(lines, stock={}):\n", "def apply(lines: list[str], stock: dict[str, int] = {}) -> dict[str, int]:\n"),
        ("def report(stock):\n", "def report(stock: dict[str, int]) -> str:\n"),
        ("def main(paths):\n", "def main(paths: list[str]) -> None:\n"),
    ], None, None),
    ("보고서에 합계 줄 추가", [(
        "    return \"\\n\".join(lines)\n",
        "    lines.append(f\"합계: {sum(stock.values()):+d}\")\n    return \"\\n\".join(lines)\n",
    )], None, None),
    ("README에 여러 파일 사용법 추가", [], README_3, None),
]


def git(repo: Path, *args: str, when: int = 0) -> None:
    stamp = f"2026-03-{when + 1:02d}T10:00:00+09:00"
    env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
    subprocess.run(
        ["git", "-c", "user.name=Lab", "-c", "user.email=lab@example.invalid",
         "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", *args],
        cwd=repo, check=True, env=env, stdout=subprocess.DEVNULL,
    )


def build(repo: Path) -> str:
    repo.mkdir(parents=True)
    git(repo, "init")
    content = BASE
    for number, (message, replacements, readme, tag) in enumerate(STEPS):
        for old, new in replacements:
            if content.count(old) != 1:
                raise RuntimeError(f"{number + 1}번째 커밋의 치환 대상이 정확히 한 번 나와야 한다: {old!r}")
            content = content.replace(old, new)
        (repo / "stock.py").write_text(content, encoding="utf-8", newline="\n")
        if readme is not None:
            (repo / "README.md").write_text(readme, encoding="utf-8", newline="\n")
        git(repo, "add", "-A", when=number)
        git(repo, "commit", "-m", message, when=number)
        if tag:
            git(repo, "tag", tag, when=number)
    return content


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("사용법: python make_history.py <만들 폴더>")
    build(Path(sys.argv[1]))
    print("만들었다:", sys.argv[1])
