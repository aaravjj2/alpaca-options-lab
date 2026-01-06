# AGEP Implementation Todo List

## Phase I: Microstructure Foundation (Weeks 1-4)
- [ ] **Week 1: High-Performance LOB Engine**
    - [ ] Fork/Init C++20 LOB repo
    - [ ] Implement Slab Allocator
    - [ ] Implement Python Bindings (pybind11)
    - [ ] Create `agep_cli.py`
- [ ] **Week 2: Persistent Tick Storage**
    - [ ] Setup TimescaleDB (Docker)
    - [ ] Define `market_ticks` Hypertable
    - [ ] Define `candles_1m` Continuous Aggregate
- [ ] **Week 3: Rigorous Testing**
    - [ ] Implement Hypothesis State Machine
    - [ ] Define Invariants (Crossed Book, Volume)
    - [ ] Setup CI Pipeline
- [ ] **Week 4: Analytics & Validation**
    - [ ] Implement OBI & Microprice metrics
    - [ ] Build Snapshot Sync Validator
    - [ ] Generate Microstructure HTML Report

## Phase II: Quantitative Core (Weeks 5-8)
- [ ] **Week 5: Event-Driven Backtester**
    - [ ] Implement Event Loop & DataHandler
    - [ ] Implement Strategy & Portfolio classes
    - [ ] Build TUI Console
- [ ] **Week 6: HRP Optimization**
    - [ ] Implement HRP with Riskfolio-Lib
    - [ ] Implement Walk-Forward Analysis
- [ ] **Week 7: Volatility Surface**
    - [ ] Implement SVI Calibration
    - [ ] Build 3D Surface Visualizer
- [ ] **Week 8: Integration**
    - [ ] Create `AlphaGenerativeEngine` Facade
    - [ ] Deploy Streamlit Dashboard

## Phase III: Pro Terminal (Weeks 9-11)
- [ ] **Week 9: Frontend Architecture**
    - [ ] Init React + TypeScript project
    - [ ] Implement Lightweight Charts component
- [ ] **Week 10: Interactive Tooling**
    - [ ] Add Indicators & Tooltips
    - [ ] Build Layer Manager
- [ ] **Week 11: Real-time Sync**
    - [ ] Implement WebSocket Client
    - [ ] Implement Crosshair Sync

## Phase IV: Autonomous Firm (Weeks 12-14)
- [ ] **Week 12: Local RAG**
    - [ ] Setup Ollama & pgvector
    - [ ] Build Ingestion Pipeline
- [ ] **Week 13: Agentic Workflows**
    - [ ] Implement LangGraph Agents
    - [ ] Build "Thought Stream" UI
- [ ] **Week 14: System Hardening**
    - [ ] Dockerize all services
    - [ ] Run Full Loop System Test
