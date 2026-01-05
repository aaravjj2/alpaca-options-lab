**Next-Generation** **Quantitative** **Infrastructure:** **A**
**Convergent** **Analysis** **of** **Event-Driven** **Backtesting,**

**High-Performance** **Microstructure,** **and** **Agentic**
**Reasoning**

**1.** **Introduction:** **The** **Architectural** **Shift** **in**
**Quantitative** **Finance**

The technological infrastructure underpinning quantitative finance is
currently undergoing a radical transformation, driven by the convergence
of high-frequency engineering,

event-driven simulation, and autonomous artificial intelligence.
Historically, the domain was bifurcated: ultra-low-latency systems were
written in C++ or FPGA for execution, while research and backtesting
occurred in Python using vectorized frameworks like pandas. This
separation created a dangerous "fidelity gap" where strategies validated
in a vector environment failed in production due to microstructure
nuances, latency, and liquidity constraints.

Today, the industry is moving toward a unified, event-driven paradigm.
This report provides an exhaustive analysis of the open-source ecosystem
facilitating this shift. We examine the transition from vectorized to
event-driven backtesting for complex instruments like options, detailed
in repositories such as Intelligent-BackTesing-System and
NautilusTrader. We analyze the engineering of Limit Order Books (LOBs)
using modern C++20 and Pybind11 to bring microstructure simulation into
the Python research layer. We explore the

"Human-in-the-Loop" visualization stack using TradingView Lightweight
Charts integrated with React and Dash. Finally, we detail the emergence
of "Agentic Alpha"—the use of LangGraph-based autonomous agents that
orchestrate financial analysis, fundamental research, and strategy
execution via the Model Context Protocol (MCP).

This report synthesizes data from over 130 technical resources to
provide a blueprint for a modern, institutional-grade trading stack
built entirely on open-source technologies.

**Implementation Status (2026-01-04)**

- Deep-Tech dashboard implemented and integrated into the main workspace (5 tabs).
- LOB visualization, TradingView-style interactive charts (lightweight-charts), Agent Workflow panel, and Event Queue monitor implemented.
- Playwright E2E tests added and passing locally; screenshots and artifacts saved under `tests/e2e_screenshots/deeptech/`.
- A lightweight TradingView fallback shim (`assets/tradingview_fallback.js`) was added to prevent remote TradingView widget loads (403) and prefer local `lightweight-charts` rendering.
- CI workflow for E2E added: `.github/workflows/e2e.yml`.

See `RELEASE_NOTES.md` for a short changelog and next steps.

**2.** **Event-Driven** **Backtesting** **Architectures:** **Beyond**
**Vectorization**

**2.1** **The** **Theoretical** **Imperative** **for** **Event-Driven**
**Systems**

Vectorized backtesting, while computationally eficient for simple signal
processing on daily bars, is fundamentally flawed for complex
derivatives strategies and realistic execution simulation. In a
vectorized system, the entire simulation timeline is available in memory
at t=0, leading to pervasive lookahead bias. Furthermore, vectorized
systems struggle to model the state-dependent nature of order
execution—specifically, how a Limit Order placed at t interacts with the
Order Book flow at t+1, t+2, etc.

The Event-Driven Architecture (EDA) resolves these issues by processing
market data strictly chronologically. The system creates an illusion of
real-time response handling by continually looping through an event
queue. This architecture allows the "drip-feeding" of market data,
replicating the exact behavior of an Order Management System (OMS) or
Portfolio Management System (PMS) in a live environment.1

**2.1.1** **Core** **Components** **of** **the** **Event** **Loop**

The anatomy of an EDA, as observed in repositories like

RickyXuPengfei/Intelligent-BackTesing-System and QuantConnect/Lean,
consists of distinct, decoupled components communicating via a central
bus.2

> ● **The** **Event** **Queue:** This is the central nervous system,
> typically implemented as a
>
> First-In-First-Out (FIFO) queue (often a Python collections.deque for
> O(1) performance). It manages the flow of information between isolated
> components, ensuring that the Strategy component never accesses data
> that has not yet been "emitted" by the Data Handler.3
>
> ● **The** **Data** **Handler:** This component abstracts the data
> source. Whether the data comes from a CSV file, a HDF5 store, or a
> live WebSocket feed, the Data Handler yields one "bar" or "tick" at a
> time. In options trading, the Data Handler is also responsible for
> "hydrating" the option chain—loading the specific contracts available
> for trading at that exact timestamp.1
>
> ● **The** **Strategy** **Engine:** Unlike vectorized scripts, the
> strategy in an EDA is a state machine. It receives a MarketEvent,
> updates its internal indicators, and potentially pushes a SignalEvent
> to the queue.
>
> ● **The** **Execution** **Handler:** This is where the simulation of
> realism occurs. It receives OrderEvents and decides when and at what
> price they are filled, generating FillEvents. This component is
> responsible for modeling slippage, transaction costs, and latency.3

**2.2** **Open** **Source** **Repositories** **and** **Architectural**
**Choices**

Several open-source projects demonstrate different approaches to
implementing this architecture, ranging from pure Python educational
tools to Rust-backed production engines.

**2.2.1** **Intelligent** **BackTesting** **System** **&** **Python**
**Implementations**

The repository RickyXuPengfei/Intelligent-BackTesing-System provides a
canonical example of a pure Python EDA. It explicitly defines the event
hierarchy to prevent lookahead bias. The system uses a while loop that
continues as long as the Data Handler has data.

> ● **Event** **Hierarchy:** The system uses specific classes for
> MarketEvent (trigger), SignalEvent (intent), OrderEvent (instruction),
> and FillEvent (confirmation). This separation of concerns allows for
> the "plug-and-play" of different execution models without rewriting
> the strategy logic.1
>
> ● **Lookahead** **Prevention:** By design, the strategy object only
> receives the latest bar via the update_bars() method after a
> MarketEvent is popped from the queue. This structural constraint makes
> lookahead bias a "structural impossibility" rather than a risk to be
> mitigated.3

**2.2.2** **NautilusTrader:** **The** **Rust-Python** **Hybrid**

For institutional-grade performance, NautilusTrader represents the
state-of-the-art. It utilizes a hybrid architecture where the core
engine, event loop, and order matching are written in Rust, while the
strategy layer remains in Python (via Cython/PyO3 integration).4

> ● **Actor** **Model:** NautilusTrader employs an actor-based
> concurrency model. Components like DataEngine, RiskEngine, and
> ExecutionEngine operate as independent actors. This allows for
> non-blocking processing, essential when simulating high-frequency
> strategies where the strategy calculation time must not block the
> ingestion of market data.5
>
> ● **Execution** **Algorithms:** NautilusTrader supports complex
> execution algorithms natively. For example, a Time-Weighted Average
> Price (TWAP) algorithm is implemented as an Actor that breaks a large
> parent order into smaller child orders. This mimics the behavior of
> institutional execution algos, allowing users to backtest not just the
> *alpha* of the strategy, but the *execution* *eficiency*.5

**2.2.3** **Lumibot** **and** **Integration-First** **Frameworks**

Lumibot takes a different approach, prioritizing ease of integration
with brokers like Interactive Brokers and Alpaca. It abstracts the event
loop into a on_trading_iteration method.

> ● **Strategy** **Lifecycle:** In Lumibot, the strategy defines a
> sleeptime (e.g., "1M" for 1 minute). The engine handles the time loop,
> calling on_trading_iteration at the specified frequency. This
> simplifies the code structure for traders who do not need tick-level
> granularity but requires robust handling of positions and orders.6
>
> ● **Live-Ready:** The architecture is designed to switch between
> backtesting and live trading by simply changing the broker object.
> This "code reuse" feature is a hallmark of
>
> well-designed EDAs.7

**2.3** **Options** **Trading** **Specifics:** **Chains,** **Greeks,**
**and** **Expiry**

Backtesting options adds exponential complexity to an EDA. Unlike
equities, where the symbol

AAPL persists, options contracts like AAPL230120C00150000 are ephemeral.

**2.3.1** **Dynamic** **Chain** **Management**

The Data Handler in an options backtester must manage the **Option**
**Chain**. At every time step, the system must know which strikes and
expirations are available.

> ● **Lumibot's** **Approach:** Lumibot provides methods like
> get_chains(asset) which returns a dictionary mapping expirations to
> strikes. This allows the strategy to dynamically select contracts
> (e.g., "Sell the 30-delta put expiring in 45 days").8
>
> ● **NautilusTrader's** **Approach:** NautilusTrader uses rigid
> InstrumentId definitions, such as ETHUSDT-PERP.BINANCE. For options,
> it treats OptionContract and OptionSpread as distinct instrument
> types. This allows for the precise modeling of exchange-defined
> spreads versus synthetic spreads constructed by the trader.10

**2.3.2** **Execution** **and** **Assignment** **Logic**

A critical failure point in many open-source backtesters is the handling
of expiration.

> ● **Assignment** **Simulation:** When the simulation clock passes the
> expiration time of a contract, the system must generate an ExpiryEvent
> or AssignmentEvent. The Portfolio Manager must intercept this event
> and update positions accordingly (e.g., converting a long Call into
> long stock if ITM).
>
> ● **Margin** **Calculation:** Options strategies often involve
> leverage. The backtester must track margin requirements dynamically.
> NautilusTrader includes a RiskEngine that calculates margin
> utilization in real-time, rejecting OrderEvents that would violate
> margin limits.11

**2.4** **Comparison** **of** **Backtesting** **Frameworks**

||
||
||
||
||
||
||

||
||
||
||
||

**3.** **High-Performance** **Limit** **Order** **Book** **(LOB)**
**Implementation**

**3.1** **The** **Necessity** **of** **Microstructure** **Simulation**

For market-making strategies, HFT, or execution optimization, OHLC bars
are insuficient. These strategies operate on the microstructure level,
reacting to changes in the **Limit** **Order** **Book** **(LOB)**.
Simulating an LOB involves reconstructing the state of bids and asks
from a stream of add, cancel, and execute messages. Due to the volume of
data (millions of messages per second in crypto markets), this component
is almost exclusively engineered in C++ for latency reasons, even if the
research is done in Python.

**3.2** **Data** **Structures** **for** **Low-Latency** **LOBs**

The choice of data structure for storing price levels determines the
asymptotic complexity of market operations. The repository
mansoor-mamnoon/limit-order-book and discussions in 12 highlight the
trade-offs.

**3.2.1** **Price** **Level** **Organization:** **Trees** **vs.**
**Arrays**

> ● **Red-Black** **Trees** **(std::map):** Repositories like
> timothewt/OrderBook often use std::map or std::set to store price
> levels. This keeps prices sorted automatically, making it O(1) to
> identify the Best Bid and Best Ask. However, inserting a new price
> level or removing an empty one is O(log N). This is acceptable for
> sparse books but suboptimal for dense books.13
>
> ● **Sparse** **Arrays** **/** **Flat** **Maps:** For maximum
> performance, modern LOBs use pre-allocated arrays where the index
> corresponds to the price tick. This allows O(1) access for all
> operations (Add, Cancel, Execute). However, this requires a defined
> price range and consumes more memory.
>
> ● **Hybrid** **Approaches:** The mansoor-mamnoon implementation uses
> PriceLevelsSparse structures, likely utilizing a hash map or a sparse
> vector to balance memory usage with access speed.14

**3.2.2** **Order** **Management:** **Intrusive** **Linked** **Lists**

Within a price level, orders must be maintained in strict price-time
priority (FIFO).

> ● **Doubly** **Linked** **Lists:** The standard approach is a doubly
> linked list of Order objects. This allows O(1) insertion at the tail
> and O(1) deletion from the middle (for cancellations) *provided* the
> system has a direct pointer to the order node.
>
> ● **Intrusive** **Lists:** High-performance implementations use
> "intrusive" lists where the next and prev pointers are embedded
> directly in the Order struct, rather than allocating a separate node
> container. This improves cache locality.12

**3.3** **C++20** **Engineering** **and** **Memory** **Optimization**

The mansoor-mamnoon/limit-order-book repository demonstrates modern
C++20 practices essential for HFT simulation.14

**3.3.1** **Slab** **Allocation** **and** **Memory** **Pools**

Dynamic memory allocation (malloc/new) is non-deterministic and slow due
to system calls. HFT systems utilize **Object** **Pools** or **Slab**
**Allocators**.

> ● **Mechanism:** A large block of memory is pre-allocated at startup
> to hold N Order objects. ● **Operation:** When an order arrives, an
> object is "claimed" from the pool. When it is
>
> canceled or filled, it is returned to the pool.
>
> ● **Benefit:** This eliminates heap fragmentation and ensures that
> Order objects are contiguous in physical memory, maximizing CPU cache
> hits during book traversal.14

**3.3.2** **The** **Matching** **Engine** **Logic**

The core matching logic is a while loop that processes a marketable
order against the resting liquidity.

> C++

||
||
||
||
||
||
||
||

||
||
||
||

> generate_trade(incoming, resting, trade_qty);

||
||
||
||

||
||
||
||
||

This loop must be highly optimized, avoiding branch mispredictions where
possible.15

**3.4** **Pybind11** **Integration:** **Bridging** **C++** **and**
**Python**

To make this high-performance engine usable in a Python research
environment, pybind11 is used to create a Python extension module.

**3.4.1** **Binding** **the** **LOB** **Class**

Repositories like Kautenja/limit-order-book demonstrate how to expose
C++ classes to Python.

> C++

||
||
||
||

||
||
||
||
||
||
||
||
||

This allows a Python script to do lob = limit_order_book.LOB() and
interact with the C++ engine directly.16

**3.4.2** **Zero-Copy** **Data** **Transfer**

A critical optimization is avoiding data copying. When the Python
strategy asks for the current

book state (e.g., to plot depth), the C++ engine should not create a new
Python list. Instead, it should return a NumPy array view of the
underlying C++ memory using py::array_t. This allows the Python process
to read the LOB state with zero latency overhead, enabling real-time
visualization of the order book dynamics.14

**3.5** **Performance** **Benchmarks**

The mansoor-mamnoon repository benchmarks the engine using captured
Binance US data. Key metrics include:

> ● **Throughput:** Processing \>20 million messages per second.
>
> ● **Latency:** The time taken to process an order and update the book
> state, typically measured in nanoseconds for pure C++ and low
> microseconds when crossing the Python boundary.14

**4.** **Real-Time** **Visualization:** **TradingView** **Lightweight**
**Charts** **in** **Python**

Effective "Human-in-the-Loop" trading requires high-performance
visualization. Matplotlib is too static; Plotly is often too heavy for
high-frequency updates. The industry standard for web-based financial
charting is **TradingView** **Lightweight** **Charts**. Integrating this
into a Python ecosystem involves specific architectural patterns using
wrappers and React components.

**4.1** **Architecture** **of** **the** **Python** **Wrapper**

The lightweight-charts-python library (authored by louisnw01) provides a
streamlined wrapper around the JavaScript library.

> ● **Webview** **Integration:** The library typically spawns a
> lightweight web server or uses a webview window to host the JavaScript
> chart.
>
> ● **API** **Design:** It exposes a Pythonic API (chart.set(df),
> chart.update(series)) that translates Python data structures (Pandas
> DataFrames) into JSON messages sent to the frontend.17
>
> ● **Real-Time** **Updates:** The library supports updating the chart
> from tick data. A loop in Python processes ticks and calls
> chart.update_from_tick(tick), which pushes the update to the JS
> frontend via internal polling or websockets. This is crucial for
> visualizing the LOB updates generated in Part 3.18

**4.2** **Dash** **Integration:** **Custom** **Components**

For web-based dashboards (e.g., a proprietary trading GUI), integrating
TradingView into **Plotly** **Dash** is necessary. The repository
tysonwu/dash-tradingview provides a specific Dash

component for this.19

**4.2.1** **React-to-Dash** **Bridge**

Dash components are built on React. To wrap the TradingView library:

> 1\. **React** **Component:** A React component is written that
> initializes createChart from the lightweight-charts npm package. It
> accepts props like data, layout, and markers.
>
> 2\. **Prop** **Serialization:** Dash serializes Python dictionaries
> into JSON props for the React component.
>
> 3\. **Component** **Lifecycle:** The React component uses useEffect
> hooks to detect changes in the data prop and calls the underlying
> series.setData() or series.update() methods of the TradingView API.20

**4.3** **Interactive** **Callbacks** **and** **Drawing** **Tools**

A critical requirement for modern trading GUIs is interactivity—allowing
the trader to draw lines that the algorithm interprets.

**4.3.1** **The** **ToolBox** **and** **Drawing** **API**

The lightweight-charts-python library includes a ToolBox feature.

> ● **Drawing** **Types:** Users can draw Trendlines, Rays, and
> Horizontal Lines.
>
> ● **Event** **Handling:** The wrapper exposes events such as
> on_horizontal_line_move.
>
> Python

||
||
||
||
||
||
||

chart.events.line_move += on_stop_loss_move

This closes the loop between discretionary analysis and algorithmic
execution. The user can visually adjust a stop-loss level on the chart,
and the Python backend immediately updates the algorithm's risk
parameters.17

**4.3.2** **Subscribe** **to** **Events** **in** **JS**

In the native JS API (used if building a custom Dash component), one
interacts with the IChartWidgetApi.

> ● **Subscribing:** widget.subscribe('drawing_event', callback).
>
> ● **Creating** **Shapes:** widget.activeChart().createShape(...). This
> allows the algorithm to programmatically draw support/resistance zones
> derived from the LOB analysis.23

**5.** **Autonomous** **Financial** **Agents:** **The** **LangGraph**
**Revolution**

The final pillar of the modern stack is the "Cognitive Layer." While the
LOB handles execution and the Backtester handles validation, **AI**
**Agents** handle reasoning. **LangGraph** moves beyond linear LLM
chains to create stateful, cyclic graphs capable of complex financial
workflows.

**5.1** **LangGraph** **Architecture:** **Nodes,** **Edges,** **and**
**State**

LangGraph models an agent as a state machine. The **State** is a shared
data structure that persists across the graph's execution cycles.24

**5.1.1** **The** **Financial** **State** **Schema**

For a financial agent, the state must capture the multi-modal nature of
the market.

> Python

||
||
||
||
||
||
||
||
||

This schema allows different "Nodes" (specialized agents) to read and
write to a common memory.

**5.2** **The** **Supervisor-Worker** **Pattern**

A robust architecture for financial analysis involves a **Supervisor**
**Agent** orchestrating

specialized workers.25

> 1\. **Supervisor** **Node:** Receives the user query ("Analyze AAPL
> for a potential gamma squeeze"). It parses the intent and routes
> tasks.
>
> 2\. **Technical** **Analyst** **Node:** Uses tools to query the
> lightweight-charts data or the NautilusTrader indicators. It checks
> RSI, MACD, and Bollinger Bands.
>
> 3\. **Microstructure** **Node:** Calls the C++ LOB engine (via
> Pybind11) to check for Order Book Imbalance or "sell walls."
>
> 4\. **Options** **Strategist** **Node:** Queries the Lumibot or OpenBB
> data providers to analyze the Option Chain, specifically looking for
> high Gamma exposure.26
>
> 5\. **Synthesis** **Node:** The Supervisor aggregates these findings.
> If the Technicals are bullish but the Microstructure shows heavy
> selling pressure, the Agent can resolve the conflict or ask for more
> data.27

**5.3** **MCP** **and** **Playwright** **Integration**

To give agents access to real-time web data and browser automation, the
**Model** **Context** **Protocol** **(MCP)** and **Playwright** are
integrated.

**5.3.1** **Playwright** **MCP** **Server**

The repository microsoft/playwright-mcp provides an MCP server that
wraps Playwright.

> ● **Functionality:** It enables the Agent to open a browser, navigate
> to a financial news site, take a snapshot of the accessibility tree
> (DOM), and extract data without visual hallucinations.28
>
> ● **Configuration:** This is configured via a JSON file (e.g.,
> mcp.json) in the VS Code or Agent environment:

||
||
||
||
||
||
||
||
||
||

> This allows the LangGraph agent to "browse" the web to verify earnings
> release dates or read SEC filings that aren't in the structured data
> feed.29

**5.4** **Example:** **The** **"Financial** **Analyst"** **Notebook**

Repositories like virattt/langgraph-financial-agent demonstrate this in
practice.

> ● **Tool** **Definition:** Functions like get_stock_prices and
> get_financial_metrics are decorated
>
> with @tool.
>
> ● **Graph** **Construction:**

||
||
||
||
||
||
||
||

> This cyclic graph allows the agent to call a tool, observe the output,
> realizing it needs *more* info, call another tool, and only then
> provide a final answer.26

**6.** **Data** **Infrastructure** **and** **Integration**

A high-performance stack requires a robust data layer. **TimescaleDB**
(a PostgreSQL extension) acts as the storage backbone.

**6.1** **TimescaleDB** **Schema** **for** **Tick** **Data**

To store the massive volume of tick data generated by the LOB and
required by the backtester, TimescaleDB's **Hypertables** are used.

> ● **Partitioning:** Data is automatically partitioned by time
> (chunking), ensuring that inserting millions of ticks per second
> doesn't degrade index performance.32
>
> ● **Continuous** **Aggregates:** The database automatically maintains
> material views for OHLC bars (1-min, 5-min, 1-hour). This ofloads the
> "resampling" logic from the Python Strategy layer to the Database
> layer.

||
||
||
||
||
||
||

> ● **Compression:** TimescaleDB's columnar compression reduces the
> storage footprint of LOB snapshots by over 90%, making it feasible to
> store historical depth data for agentic training.33

**6.2** **OpenBB** **SDK** **as** **Data** **Router**

The **OpenBB** **SDK** (openbb-core) acts as a unified data router. It
standardizes inputs from various providers (Polygon, YFinance, Fred).

> ● **Integration:** The LangGraph agent uses OpenBB functions as Tools.
> Instead of writing custom API wrappers for every vendor, the Agent
> calls obb.equity.price.historical(), and
>
> OpenBB handles the routing and normalization.35
>
> ● **Pydantic** **Models:** OpenBB V4 uses Pydantic for data
> validation, which integrates natively with LangGraph's type checking,
> ensuring that agents don't hallucinate invalid parameters.37

**7.** **Conclusion:** **The** **Converged** **Stack**

The repositories and technologies analyzed in this report—NautilusTrader
for execution, mansoor-mamnoon/limit-order-book for microstructure,
lightweight-charts-python for visualization, and LangGraph for
reasoning—form a cohesive, institutional-grade trading stack.

**Key** **Takeaways:**

> 1\. **Hybrid** **Eficiency:** The shift to Rust/C++ cores (Nautilus,
> LOB) with Python bindings enables the "best of both worlds": the
> performance required for HFT simulation and the flexibility required
> for AI research.
>
> 2\. **Visual** **Interaction:** Visualization is no longer a passive
> output but an active input. Interactive charts allow human traders to
> guide autonomous agents, creating a robust "Centaur" model of trading.
>
> 3\. **Cognitive** **Loops:** LangGraph transforms automated trading
> from simple "If-Then" logic to goal-oriented "Reasoning." Agents can
> now diagnose their own strategy failures, perform multi-step
> fundamental analysis, and adapt to market regimes in ways that static
> algorithms cannot.

This infrastructure democratizes capabilities previously reserved for
top-tier high-frequency trading firms, providing open-source pathways to
build the next generation of intelligent financial systems.

**8.** **Appendix:** **Comparative** **Technology** **Tables** **8.1**
**Limit** **Order** **Book** **Implementations**

||
||
||
||

||
||
||
||

**8.2** **Visualization** **Wrappers**

||
||
||
||
||
||

**8.3** **Agent** **Frameworks** **in** **Finance**

||
||
||
||
||
||

**Works** **cited**

> 1\. RickyXuPengfei/Intelligent-BackTesing-System: Event-Driven
> BackTesting Framework, accessed on January 4, 2026,
> [<u>https://github.com/RickyXuPengfei/Intelligent-BackTesing-System</u>](https://github.com/RickyXuPengfei/Intelligent-BackTesing-System)
>
> 2\. Lean Algorithmic Trading Engine by QuantConnect (Python, C#) -
> GitHub, accessed on January 4, 2026,
> [<u>https://github.com/QuantConnect/Lean</u>](https://github.com/QuantConnect/Lean)
>
> 3\. How I Built an Event-Driven Backtesting Engine in Python \| by
> Timothy Kimutai \| Medium, accessed on January 4, 2026,
>
> [<u>https://timkimutai.medium.com/how-i-built-an-event-driven-backtesting-engine</u>](https://timkimutai.medium.com/how-i-built-an-event-driven-backtesting-engine-in-python-25179a80cde0)
> [<u>-in-python-25179a80cde0</u>](https://timkimutai.medium.com/how-i-built-an-event-driven-backtesting-engine-in-python-25179a80cde0)
>
> 4\. nautilus_execution - Rust - Docs.rs, accessed on January 4, 2026,
> [<u>https://docs.rs/nautilus-execution</u>](https://docs.rs/nautilus-execution)
>
> 5\. Execution \| NautilusTrader Documentation, accessed on January 4,
> 2026,
> [<u>https://nautilustrader.io/docs/nightly/concepts/execution/</u>](https://nautilustrader.io/docs/nightly/concepts/execution/)
>
> 6\. A Real-World Trade Strategy Lumibot Backtest: Since the Devs Gave
> a
>
> Not-so-useful “2+2” Type Example on Their Docs \| by Tari Yekorogha \|
> Nov, 2025, accessed on January 4, 2026,
>
> [<u>https://tariyekorogha.medium.com/a-real-world-trade-strategy-lumibot-backtest</u>](https://tariyekorogha.medium.com/a-real-world-trade-strategy-lumibot-backtest-since-the-devs-gave-a-not-so-useful-2-2-type-bfe109a870f6)
> [<u>-since-the-devs-gave-a-not-so-useful-2-2-type-bfe109a870f6</u>](https://tariyekorogha.medium.com/a-real-world-trade-strategy-lumibot-backtest-since-the-devs-gave-a-not-so-useful-2-2-type-bfe109a870f6)
>
> 7\. lumibot/lumibot/example_strategies/simple_start_single_file.py at
> dev - GitHub, accessed on January 4, 2026,
> [<u>https://github.com/Lumiwealth/lumibot/blob/dev/lumibot/example_strategies/simp</u>](https://github.com/Lumiwealth/lumibot/blob/dev/lumibot/example_strategies/simple_start_single_file.py)
> [<u>le_start_single_file.py</u>](https://github.com/Lumiwealth/lumibot/blob/dev/lumibot/example_strategies/simple_start_single_file.py)
>
> 8\. Options - Lumibot Documentation - Lumiwealth, accessed on January
> 4, 2026,
> [<u>https://lumibot.lumiwealth.com/strategy_methods.options.html</u>](https://lumibot.lumiwealth.com/strategy_methods.options.html)
>
> 9\. self.get_chains - Lumibot Documentation - Lumiwealth, accessed on
> January 4, 2026,
> [<u>https://lumibot.lumiwealth.com/strategy_methods.options/lumibot.strategies.strat</u>](https://lumibot.lumiwealth.com/strategy_methods.options/lumibot.strategies.strategy.Strategy.get_chains.html)
> [<u>egy.Strategy.get_chains.html</u>](https://lumibot.lumiwealth.com/strategy_methods.options/lumibot.strategies.strategy.Strategy.get_chains.html)
>
> 10\. Instruments \| NautilusTrader Documentation, accessed on January
> 4, 2026,
> [<u>https://nautilustrader.io/docs/latest/concepts/instruments/</u>](https://nautilustrader.io/docs/latest/concepts/instruments/)
>
> 11\. Strategies \| NautilusTrader Documentation, accessed on January
> 4, 2026,
> [<u>https://nautilustrader.io/docs/latest/concepts/strategies/</u>](https://nautilustrader.io/docs/latest/concepts/strategies/)
>
> 12\. How to Build a Fast Limit Order Book - Github-Gist, accessed on
> January 4, 2026,
> [<u>https://gist.github.com/halfelf/db1ae032dc34278968f8bf31ee999a25</u>](https://gist.github.com/halfelf/db1ae032dc34278968f8bf31ee999a25)
>
> 13\. timothewt/OrderBook: High-performance C++ Implementation of a
> Limit Order Book and a Matching Engine - GitHub, accessed on January
> 4, 2026,
> [<u>https://github.com/timothewt/OrderBook</u>](https://github.com/timothewt/OrderBook)
>
> 14\. High-performance limit order book engine with C++ core and Python
> SDK. Processes 20M+ msgs/sec with µs latency. Supports real
> crypto/equity data replay, spread/imbalance/impact analytics, and
> backtesting of VWAP, TWAP, POV, and market-making strategies with
> reproducible PnL and risk metrics. - GitHub, accessed on January 4,
> 2026,
>
> [<u>https://github.com/mansoor-mamnoon/limit-order-book</u>](https://github.com/mansoor-mamnoon/limit-order-book)

15\. limit-order-book · GitHub Topics, accessed on January 4, 2026,
[<u>https://github.com/topics/limit-order-book</u>](https://github.com/topics/limit-order-book)

16\. A C++ and Python implementation of the limit order book. - GitHub,
accessed on January 4, 2026,
[<u>https://github.com/Kautenja/limit-order-book</u>](https://github.com/Kautenja/limit-order-book)

17\. lightweight-charts-python: Effortlessly Create Eficient Financial
Candlestick Charts with Python \| by Meng Li \| Top Python Libraries \|
Medium, accessed on January 4, 2026,

> [<u>https://medium.com/top-python-libraries/lightweight-charts-python-effortlessly-create-eficient-financial-candlestick-charts-with-python-a786c315a2a4</u>](https://medium.com/top-python-libraries/lightweight-charts-python-effortlessly-create-efficient-financial-candlestick-charts-with-python-a786c315a2a4)

18\. lightweight-charts-python - PyPI, accessed on January 4, 2026,
[<u>https://pypi.org/project/lightweight-charts/</u>](https://pypi.org/project/lightweight-charts/)

19\. Tradingview Lightweight Charts wrapper for Plotly Dash apps -
GitHub, accessed on January 4, 2026,
[<u>https://github.com/tysonwu/dash-tradingview</u>](https://github.com/tysonwu/dash-tradingview)

20\. Reference - Dash Tradingview Lightweight Charts Component v0.1.1
documentation, accessed on January 4, 2026,

> [<u>https://dash-tradingview.readthedocs.io/en/latest/reference.html</u>](https://dash-tradingview.readthedocs.io/en/latest/reference.html)

21\. Getting started \| Lightweight Charts - GitHub Pages, accessed on
January 4, 2026,
[<u>https://tradingview.github.io/lightweight-charts/docs</u>](https://tradingview.github.io/lightweight-charts/docs)

22\. AbstractChart - LightweightChartsPython - Read the Docs, accessed
on January 4, 2026,

> [<u>https://lightweight-charts-python.readthedocs.io/en/latest/reference/abstract_ch</u>](https://lightweight-charts-python.readthedocs.io/en/latest/reference/abstract_chart.html)
> [<u>art.html</u>](https://lightweight-charts-python.readthedocs.io/en/latest/reference/abstract_chart.html)

23\. Drawings API \| Advanced Charts Documentation - TradingView,
accessed on January 4, 2026,

> [<u>https://www.tradingview.com/charting-library-docs/latest/ui_elements/drawings/d</u>](https://www.tradingview.com/charting-library-docs/latest/ui_elements/drawings/drawings-api)
> [<u>rawings-api</u>](https://www.tradingview.com/charting-library-docs/latest/ui_elements/drawings/drawings-api)

24\. LangGraph Tutorial: Building LLM Agents with LangChain's Agent
Framework -Zep, accessed on January 4, 2026,

> [<u>https://www.getzep.com/ai-agents/langgraph-tutorial/</u>](https://www.getzep.com/ai-agents/langgraph-tutorial/)

25\. Build an intelligent financial analysis agent with LangGraph and
Strands Agents -AWS, accessed on January 4, 2026,

> [<u>https://aws.amazon.com/blogs/machine-learning/build-an-intelligent-financial-an</u>](https://aws.amazon.com/blogs/machine-learning/build-an-intelligent-financial-analysis-agent-with-langgraph-and-strands-agents/)
> [<u>alysis-agent-with-langgraph-and-strands-agents/</u>](https://aws.amazon.com/blogs/machine-learning/build-an-intelligent-financial-analysis-agent-with-langgraph-and-strands-agents/)

26\. GenAI/Agent/Langgraph/finance_agent/financial_analyst.ipynb at
main - GitHub, accessed on January 4, 2026,
[<u>https://github.com/Abhinavk910/GenAI/blob/main/Agent/Langgraph/finance_agen</u>](https://github.com/Abhinavk910/GenAI/blob/main/Agent/Langgraph/finance_agent/financial_analyst.ipynb)
[<u>t/financial_analyst.ipynb</u>](https://github.com/Abhinavk910/GenAI/blob/main/Agent/Langgraph/finance_agent/financial_analyst.ipynb)

27\. Creating and Registering LangGraph based Financial Analysis Agent,
accessed on January 4, 2026,

> [<u>https://innovationlab.fetch.ai/resources/docs/examples/other-frameworks/financi</u>](https://innovationlab.fetch.ai/resources/docs/examples/other-frameworks/financial-analysis-ai-agent)
> [<u>al-analysis-ai-agent</u>](https://innovationlab.fetch.ai/resources/docs/examples/other-frameworks/financial-analysis-ai-agent)

28\. microsoft/playwright-mcp: Playwright MCP server - GitHub, accessed
on January 4, 2026,
[<u>https://github.com/microsoft/playwright-mcp</u>](https://github.com/microsoft/playwright-mcp)

29\. How to debug a web app with Playwright MCP and GitHub Copilot,
accessed on

> January 4, 2026,
>
> [<u>https://github.blog/ai-and-ml/github-copilot/how-to-debug-a-web-app-with-pla</u>](https://github.blog/ai-and-ml/github-copilot/how-to-debug-a-web-app-with-playwright-mcp-and-github-copilot/)
> [<u>ywright-mcp-and-github-copilot/</u>](https://github.blog/ai-and-ml/github-copilot/how-to-debug-a-web-app-with-playwright-mcp-and-github-copilot/)

30\. Use MCP servers in VS Code, accessed on January 4, 2026,
[<u>https://code.visualstudio.com/docs/copilot/customization/mcp-servers</u>](https://code.visualstudio.com/docs/copilot/customization/mcp-servers)

31\. LangGraph-financial-agent.ipynb - GitHub Gist, accessed on January
4, 2026,
[<u>https://gist.github.com/virattt/ba0b660cdcaf4161ca1e6e5d8b5de4f8</u>](https://gist.github.com/virattt/ba0b660cdcaf4161ca1e6e5d8b5de4f8)

32\. Scaling Real-Time Tick-by-Tick Charting with TimescaleDB \| by ansu
jain -Medium, accessed on January 4, 2026,

> [<u>https://medium.com/@ansujain/scaling-real-time-tick-by-tick-charting-with-time</u>](https://medium.com/@ansujain/scaling-real-time-tick-by-tick-charting-with-timescaledb-7d29dd9034e6)
> [<u>scaledb-7d29dd9034e6</u>](https://medium.com/@ansujain/scaling-real-time-tick-by-tick-charting-with-timescaledb-7d29dd9034e6)

33\. Analyze financial tick data - Set up the dataset - Tiger Data
Documentation, accessed on January 4, 2026,
[<u>https://www.tigerdata.com/docs/tutorials/latest/financial-tick-data/financial-tick-dataset</u>](https://www.tigerdata.com/docs/tutorials/latest/financial-tick-data/financial-tick-dataset)

34\. About compression - Tiger Data Documentation, accessed on January
4, 2026,
[<u>https://www.tigerdata.com/docs/use-timescale/latest/compression/about-compr</u>](https://www.tigerdata.com/docs/use-timescale/latest/compression/about-compression)
[<u>ession</u>](https://www.tigerdata.com/docs/use-timescale/latest/compression/about-compression)

35\. OpenBB-finance/OpenBB: Financial data platform for analysts, quants
and AI agents. - GitHub, accessed on January 4, 2026,

> [<u>https://github.com/OpenBB-finance/OpenBB</u>](https://github.com/OpenBB-finance/OpenBB)

36\. OpenBB Platform - A Complete Guide - AlgoTrading101 Blog, accessed
on January 4, 2026,
[<u>https://algotrading101.com/learn/openbb-platform-guide/</u>](https://algotrading101.com/learn/openbb-platform-guide/)

37\. Exploring the architecture behind the OpenBB Platform, accessed on
January 4, 2026,

> [<u>https://openbb.co/blog/exploring-the-architecture-behind-the-openbb-platform</u>](https://openbb.co/blog/exploring-the-architecture-behind-the-openbb-platform)
