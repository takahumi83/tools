#!/usr/bin/env python3
"""
booklist_formatter.py
---------------------
X投稿の本紹介テキストを整形するスクリプト。

【入力フォーマット（どちらにも対応）】
パターンA: 書名とURLが連結されている
  超知能ＡＩをつくれば人類は絶滅するhttps://amzn.to/4cs2xP7
  今週の小説。諸々のことは分かりつつも、SF小説として楽しく読むスタンス

パターンB: すでに分離されている
  超知能ＡＩをつくれば人類は絶滅する
  https://amzn.to/4cs2xP7
  今週の小説。諸々のことは分かりつつも、SF小説として楽しく読むスタンス

【出力フォーマット】
1.超知能ＡＩをつくれば人類は絶滅する
https://amzn.to/4cs2xP7
今週の小説。諸々のことは分かりつつも、SF小説として楽しく読むスタンス

2.AWSではじめるMCP実践ガイド……
...

【使い方】
  python3 booklist_formatter.py input.txt
  python3 booklist_formatter.py input.txt -o output.txt
"""

import re
import sys
import argparse
from pathlib import Path


def split_title_and_url(line: str) -> list[str]:
    """書名+URLが連結された1行を [書名, URL, (残り)] に分割する。"""
    match = re.match(r'^(.+?)(https?://\S+)(.*)$', line)
    if match:
        title = match.group(1).strip()
        url = match.group(2).strip()
        remainder = match.group(3).strip()
        result = []
        if title:
            result.append(title)
        result.append(url)
        if remainder:
            result.append(remainder)
        return result
    return [line]


def parse_blocks(text: str) -> list[list[str]]:
    """テキストをブロック（書名・URL・コメントのリスト）に分解する。"""
    raw_blocks = text.strip().split('\n\n')
    blocks = []
    for raw in raw_blocks:
        raw = raw.strip()
        if not raw:
            continue
        lines = []
        for line in raw.split('\n'):
            lines.extend(split_title_and_url(line))
        # 空行を除去
        lines = [l for l in lines if l.strip()]
        if lines:
            blocks.append(lines)
    return blocks


def format_blocks(blocks: list[list[str]]) -> str:
    """ブロックリストを番号付きテキストに整形する。"""
    result = []
    for i, lines in enumerate(blocks, 1):
        lines[0] = f"{i}.{lines[0]}"
        result.append('\n'.join(lines))
    return '\n\n'.join(result)


def main():
    parser = argparse.ArgumentParser(
        description='X投稿の本紹介テキストを整形する'
    )
    parser.add_argument('input', help='入力ファイルパス')
    parser.add_argument('-o', '--output', help='出力ファイルパス（省略時は input_formatted.txt）')
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"エラー: ファイルが見つかりません → {input_path}", file=sys.stderr)
        sys.exit(1)

    text = input_path.read_text(encoding='utf-8')
    blocks = parse_blocks(text)
    output_text = format_blocks(blocks)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.parent / f"{input_path.stem}_formatted.txt"

    output_path.write_text(output_text, encoding='utf-8')
    print(f"完了: {len(blocks)}冊を整形 → {output_path}")


if __name__ == '__main__':
    main()
