# ShabekuriAI Skills

しゃべくりAI の MCP を、Claude・ChatGPT などの AI から使うためのスキル（手順書）です。

| スキル | 内容 |
|---|---|
| [shabekuri-ai](skills/shabekuri-ai/SKILL.md) | ツールの正しい使い方。どの順番で呼ぶか、どこで利用者に確認するか、失敗したときにどうするか |
| [shabekuri-anime-conte](skills/shabekuri-anime-conte/SKILL.md) | アニメ風コント動画の作り方。台本、ポーズ替え、カット割り、背景の描き方、テンプレートの座標 |

`shabekuri-anime-conte` は、ツールの呼び方を `shabekuri-ai` に任せています。**使うときは 2 つとも入れてください。**

> このスキルは MCP の接続そのものは行いません。先にしゃべくりAI の「MCP連携」画面から、使う AI に MCP を接続してください。
> Claude Code はまだログインでの接続に対応していません。対応したら、プラグインに接続の設定を入れる予定です。

利用者・組織の管理者など、どのロールでも同じスキルを使います。権限が無い操作は、AI が始める前に確かめて、利用者に代わりの方法を示します（[ロールと接続で権限が変わる](skills/shabekuri-ai/SKILL.md#ロールと接続で権限が変わる)）。

## 中身

| パス | 内容 |
|---|---|
| [skills/shabekuri-ai/](skills/shabekuri-ai/) | ツールの使い方。`references/` に段階ごとの手順（動画制作、台本編集、素材の送信、テンプレート管理、再送と失敗時） |
| [skills/shabekuri-anime-conte/](skills/shabekuri-anime-conte/) | アニメ風コントの作り方。`references/` に座標の決まりとテンプレートの例、`scripts/` に背景を描く Python |
| [evals/](evals/) | AI が期待どおりに動くかを確かめるシナリオ（ツールの呼び方、アニメ風コント） |
| [tools/shabekuri-mcp-tools.json](tools/shabekuri-mcp-tools.json) | 顧客用 MCP で公開されているツールの一覧（検査に使う） |

対象はしゃべくりAI の MCP 接続（`/mcp/v1/user`）です。

## 入れ方

### Claude（claude.ai・Claude Desktop）

1. `skills/` の中のフォルダーを、1 つずつ zip にします。
   ```bash
   cd skills && zip -r shabekuri-ai.zip shabekuri-ai && zip -r shabekuri-anime-conte.zip shabekuri-anime-conte
   ```
2. Claude の「設定」→「機能」→「スキル」から、zip を 1 つずつアップロードします。

### Claude Code

```bash
claude plugin marketplace add dle-inc/ShabekuriAI-Skills
```

```bash
claude plugin install shabekuri-ai@shabekuri-ai-skills
```

プラグインを入れると、2 つのスキルがどちらも入ります。または `skills/` の中のフォルダーを `~/.claude/skills/` にコピーします。

### ChatGPT・その他のアプリ

スキル（`SKILL.md`）の読み込みに対応しているアプリでは、`skills/` の中のフォルダーをそのまま入れてください。

対応していない場合は、プロジェクト（または GPT）に各スキルの `SKILL.md`・`references/`・`scripts/` のファイルを添付し、指示に次の文を入れてください。添付すると `SKILL.md` の名前が重なるので、`shabekuri-ai_SKILL.md` のように名前を変えてから添付します。

```text
しゃべくりAI のツールを使うときは、添付の shabekuri-ai_SKILL.md の手順に従ってください。
アニメ風の動画を作るときは、shabekuri-anime-conte_SKILL.md にも従ってください。
必要に応じて references/ のファイルを読んでください。
```

## 組織ごとの情報

キャラクターの ID、ポーズの ID、配置の実績値など、特定の組織でしか意味の無い情報はこのリポジトリに入れません。
AI は毎回 `list_characters`・`list_character_poses` で取得します。決まった配役や配置を使いたい場合は、別のファイルにまとめて、各アプリのプロジェクトなどに添付してください。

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
4. [evals/](evals/) のシナリオを実際のアプリで試し、結果を記録する

検査では、スキルに書いたツール名がすべて公開されているかと、`SKILL.md` の frontmatter（`name`・`description`）が正しいかを確かめます。

## ライセンス

[MIT](LICENSE)
