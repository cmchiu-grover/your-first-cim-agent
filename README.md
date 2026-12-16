# Your First CIM Agent

[Your First CIM](https://github.com/cmchiu-grover/your-first-cim) 的 SKILL 與 MCP 專案，用於示範 Agentic Workflow。

可以對 AI Agent 用對話問答，不用在 dashboard 上
點來點去：設備狀態、標準工時、每日生產紀錄、OEE 彙總，也包含跨日期或跨設備的交叉比較。

## 架構：agentic workflow

本專案 Agent 透過 domain knowledge 的 SKILL，連到 **MCP** server，藉由唯讀的 SQL tools 查詢，Agent 把結果整理成符合回答契約的結構化回答，經 `validate_answer` 驗證通過後才呈現（generate → validate → repair）。

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "Segoe UI, Noto Sans TC, sans-serif", "fontSize": "17px", "primaryTextColor": "#17233b", "lineColor": "#64748b"}, "flowchart": {"curve": "basis", "nodeSpacing": 45, "rankSpacing": 70, "padding": 18}}}%%
flowchart LR
    subgraph Z1["① AGENT + SKILL"]
        direction TB
        U["👤 使用者<br/><small>自然語言提問</small>"]
        A["🤖 專案 Agent<br/><small>聊天介面</small>"]
        SK["📘 SKILL.md<br/><small>tool 選擇 · 回答規則 · 驗證流程</small>"]
        B["🧾 結構化回答 B<br/><small>facts · conclusion · scope</small>"]
        R["📊 回答 / 報告<br/><small>數值 · 差異 · 查詢範圍</small>"]
        U -->|"1 · 提問"| A
        SK -.->|"引導"| A
        A -->|"6 · 整理成資料 B"| B
    end

    subgraph Z2["② MCP SERVER — 這個 repo"]
        direction TB
        S["⚡ FastMCP Server<br/><small>streamable HTTP · /mcp</small>"]
        T["🧰 唯讀查詢 Tools<br/><small>query_production · get_equipment_status<br/>get_standard_times · get_oee_summary · compare_oee</small>"]
        Q["🗄️ SQL 查詢層<br/><small>mcp_server/db.py</small>"]
        V["✅ validate_answer<br/><small>格式＋語意驗證 · 結構化錯誤</small>"]
        C["📜 回答契約<br/><small>contracts/answer.schema.json</small>"]
        S --> T --> Q
        C -.->|"定義 B 的格式"| V
    end

    subgraph Z3["③ YOUR FIRST CIM"]
        direction TB
        APP["🏭 CIM Web App<br/><small>FastAPI · dashboard · Gantt</small>"]
        DB[("🐬 MySQL<br/><small>prod_info · eqp_status<br/>standard_times · final_oee</small>")]
        APP -->|"讀 / 寫"| DB
    end

    A ==>|"2 · 透過 MCP client 呼叫 tool"| S
    Q ==>|"3 · 唯讀 SQL"| DB
    DB -.->|"4 · 資料列"| Q
    T -.->|"5 · 資料 A（tool 結果）"| A
    B ==>|"7 · 送 B＋A 驗證"| V
    V -.->|"不通過：依錯誤修復（最多 3 輪）"| B
    V ==>|"8 · 通過才呈現"| R

    classDef agent fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#17233b
    classDef skill fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#17233b
    classDef mcp fill:#ccfbf1,stroke:#0f766e,stroke-width:2px,color:#17233b
    classDef valid fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#17233b
    classDef cim fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#17233b
    classDef db fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#17233b
    class U,A,B,R agent
    class SK skill
    class S,T,Q mcp
    class V,C valid
    class APP cim
    class DB db
    style Z1 fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1d4ed8
    style Z2 fill:#f0fdfa,stroke:#0f766e,stroke-width:2px,color:#0f766e
    style Z3 fill:#fff7ed,stroke:#ea580c,stroke-width:2px,color:#c2410c
```

對話的流程：

1. 使用者在 Agent 的聊天對話視窗提問。
2. SKILL 的內容會讓 Agent 知道哪些 tool 適合回答問題或該怎麼回答。
3. Agent 透過呼叫 MCP tool。
4. Tool 對資料庫執行 SQL 查詢，並回傳資料。
5. Agent 把資料 A 整理成結構化回答 B（facts、conclusion、scope），需要時包含交叉比較。
6. Agent 呼叫 `validate_answer`，以回答契約驗證 B 的格式與數字是否能追溯到 A。
7. 不通過時依結構化錯誤修復 B 後重驗，最多 3 輪；通過才呈現回答，格式可直接放進報告。

## 本專案用於示範的內容

內部系統與本專案示範的對應：

| 內部系統                             | Your First CIM                          |
| ------------------------------------ | --------------------------------------- |
| 有聊天介面的內部 Agent 平台          | 任何支援 MCP 的 Agent / 聊天 client     |
| 為平台 Agent 寫的領域 SKILL          | `skills/your-first-cim/SKILL.md`        |
| FastMCP server，streamable HTTP 傳輸 | `mcp_server/server.py`，相同傳輸        |
| 查詢資料的唯讀 SQL tools             | 查 Your First CIM MySQL 表的 5 個查詢 tools，另加 1 個回答驗證 tool |
| 專案報告用的交叉比較分析             | `compare_oee` 跨日期範圍 / 設備         |
| 回答契約與驗證（generate-validate-repair） | `contracts/answer.schema.json` + `validate_answer` tool |
| Agent 評估案例                       | `evals/cases.yaml`（tool 選擇／邊界／validator） |
| 專有資料來源                         | Your First CIM 的模擬生產資料           |

## 目錄結構

```
skills/your-first-cim/SKILL.md   # agent skill：何時／如何使用 tools
mcp_server/server.py             # 提供唯讀查詢 tools 的 MCP server
mcp_server/db.py                 # MySQL 存取層（env 設定）
mcp_server/validation.py         # 回答契約 validator（格式＋語意檢查）
contracts/answer.schema.json     # 結構化回答（資料 B）的 JSON 契約
evals/cases.yaml                 # 評估案例：tool 選擇／邊界／validator
evals/run_evals.py               # 評估計分器（validator 類可直接執行）
tests/test_tools.py              # 在 schema 鏡像上執行 tool SQL 的測試
tests/test_validation.py         # validator golden cases
.env.example                     # 複製成 .env 並填寫
```

## MCP tools

| Tool                   | 回答什麼                                                                                               |
| ---------------------- | ------------------------------------------------------------------------------------------------------ |
| `query_production`     | 依建立日期、產品代碼／名稱或訂單狀態篩選的工單 (`work_orders` + `prod_info`)                           |
| `get_equipment_status` | 每台設備最新一筆狀態事件，含站點／模組 (`eqp_status` + `eqp_info` + `station_info` + `status_types`)   |
| `get_standard_times`   | 每個產品、設備類型與站點的標準作業時間 (`standard_times` + `prod_info` + `eqp_types` + `station_info`) |
| `get_oee_summary`      | 某日期範圍的每日 OEE，可選單一設備 (`final_oee`)                                                       |
| `compare_oee`          | 交叉比較兩個日期範圍的平均 OEE，可選單一設備，附資料列數                                               |
| `validate_answer`      | 驗證結構化回答是否符合回答契約（格式＋數字追溯來源資料），回傳結構化錯誤供修復                         |

## 執行

```bash
pip install -r requirements.txt
cp .env.example .env   # 把 CIM_DB_* 設成你的 Your First CIM MySQL
python -m mcp_server.server
# MCP endpoint：http://127.0.0.1:8000/mcp（.env 裡的 MCP_HOST / MCP_PORT）
```

Agent 的 MCP 指向該 endpoint，例如：

```json
{
  "mcpServers": {
    "your-first-cim": { "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

Agent 再把 `skills/your-first-cim/SKILL.md` 載入，
讓它知道何時呼叫哪個 tool。

## Docker / Codex (VS Code)

```bash
docker build -t your-first-cim-agent .
docker run --rm -p 8001:8000 --env-file .env your-first-cim-agent
# host 上的 MCP endpoint：http://127.0.0.1:8001/mcp
#（用 8001 是因為 CIM backend 已占用 host port 8000）
```

Codex（CLI 與 VS Code extension 共用設定）透過 streamable HTTP 連線。
在 demo 根目錄的 `.codex/config.toml`（只限 trusted project）：

```toml
[mcp_servers.your-first-cim]
url = "http://127.0.0.1:8001/mcp"
```

Codex 從 `.agents/skills/<名稱>/SKILL.md` 發現專案 skill，所以把這個
repo 的 skill 連結到 workspace 根目錄，不要複製：
`your-first-cim-demo/.agents/skills/your-first-cim` ->
`your-first-cim-agent/skills/your-first-cim` （Windows 用 junction）.

## 回答契約、驗證與評估（Validation / Evaluation）

Agent 回覆前先把查詢結果整理成結構化資料 B，格式由
`contracts/answer.schema.json` 定義（`contract_version`、
`answer_type`、`scope`、`facts`、`conclusion`、`row_count`），
再呼叫 MCP tool `validate_answer` 驗證，通過才呈現；不通過就依
結構化錯誤清單（field / code / expected / actual）修復後重驗，
最多 3 輪。驗證分兩層：JSON Schema 格式檢查，以及語意檢查——
B 的數字必須能追溯到 tool 回傳的資料 A、比較題必須同時有
`avg_oee_a`、`avg_oee_b`、`delta` 且 delta 一致、查無資料時
不得捏造 facts。實作在 `mcp_server/validation.py`（純函數、
無副作用），流程寫在 SKILL 的 Answer contract 一節。

評估案例在 `evals/cases.yaml`，分 tool 選擇、邊界（離題、寫入
要求、空結果）與 validator 三類。validator 類是確定性的，
`python -m evals.run_evals` 可直接執行計分；agent 類需要實際
agent（Codex 或公司平台）執行後記錄結果。validator 的 golden
cases 同時放在 `tests/test_validation.py`，CI 每次跑
`pytest` 都會驗證契約沒有被改鬆。
