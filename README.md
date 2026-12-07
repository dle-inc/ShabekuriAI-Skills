# ShabekuriAI Skills

しゃべくりAI の MCP を、Claude・ChatGPT などの AI から正しく使うためのスキル（手順書）です。
MCP のツールを「どの順番で」「どこで利用者に確認しながら」使うかをまとめています。

> このスキルは MCP の接続そのものは行いません。先にしゃべくりAI の「MCP連携」画面から、使う AI に MCP を接続してください。

## 中身

| パス | 内容 |
|---|---|
| [skills/shabekuri-ai/SKILL.md](skills/shabekuri-ai/SKILL.md) | スキル本体。守ること、基本の流れ、やりたいこと別のツール |
| [skills/shabekuri-ai/references/](skills/shabekuri-ai/references/) | 段階ごとの詳しい手順（動画制作、台本編集、素材の送信、テンプレート管理、再送と失敗時） |
| [evals/scenarios.md](evals/scenarios.md) | AI が期待どおりにツールを呼ぶかを確かめるシナリオ |
| [tools/shabekuri-mcp-tools.json](tools/shabekuri-mcp-tools.json) | 顧客用 MCP で公開されているツールの一覧（検査に使う） |

対象はしゃべくりAI の MCP 接続（`/mcp/v1/user`）です。

## 入れ方

### Claude（claude.ai・Claude Desktop）

1. このリポジトリの `skills/shabekuri-ai` フォルダーを zip にします。
   ```bash
   cd skills && zip -r shabekuri-ai.zip shabekuri-ai
   ```
2. Claude の「設定」→「機能」→「スキル」から zip をアップロードします。

### Claude Code

```bash
claude plugin marketplace add dle-inc/ShabekuriAI-Skills
```

```bash
claude plugin install shabekuri-ai@shabekuri-ai-skills
```

または `skills/shabekuri-ai` を `~/.claude/skills/` にコピーします。

### ChatGPT・その他のアプリ

スキル（`SKILL.md`）の読み込みに対応しているアプリでは、`skills/shabekuri-ai` フォルダーをそのまま入れてください。

対応していない場合は、プロジェクト（または GPT）に `SKILL.md` と `references/` のファイルを添付し、指示に次の 1 文を入れてください。

```text
しゃべくりAI のツールを使うときは、添付の SKILL.md の手順に従い、必要に応じて references/ のファイルを読んでください。
```

## 更新のしかた

しゃべくりAI の MCP でツールが増えた・変わったときは、次の順で更新します。

1. `tools/shabekuri-mcp-tools.json` を新しいツール一覧に合わせる
2. スキルの手順を直す
3. 検査を通す
   ```bash
   python3 scripts/check_skills.py
   ```
   ```bash
   python3 -m unittest discover -s tests -v
   ```
4. [evals/scenarios.md](evals/scenarios.md) のシナリオを実際のアプリで試し、結果を記録する

検査では、スキルに書いたツール名がすべて公開されているかと、`SKILL.md` の frontmatter（`name`・`description`）が正しいかを確かめます。

## ライセンス

[MIT](LICENSE)
