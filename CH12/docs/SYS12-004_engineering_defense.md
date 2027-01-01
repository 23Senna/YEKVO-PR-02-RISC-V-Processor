# SYS12-004 Ten documents, one chain

Behaviour to defend: an instruction that the core does not accept never changes a stored value.

| No | Document (layer) | What it says | Kind | Source | Anchor |
|---|---|---|---|---|---|
| 1 | Requirement row (2, project) | Any other status blocks the memory write | fact | requirements/hds/HDS-CH11.md | HDS-CORE-023 \| Any other status blocks the memory write |
| 2 | Decision record (2, project) | The core stops and writes nothing | fact | requirements/adr/ADR-CH11-001.md | writes nothing and shows its status |
| 3 | Interface table (2, project) | One write request, four strobes | fact | requirements/interfaces/CH11_interfaces.md | mem_write_o, mem_wdata_o, mem_wstrb_o |
| 4 | Prediction (2, project) | The first wrong row of each defect, written before the run | fact | CH11/predictions.md | predictions (written and committed before any CH11 run) |
| 5 | Reference model (3, executable) | Any other status changes nothing | fact | CH11/model/step_model.py | A status other than supported changes nothing. |
| 6 | Assertion (3, executable) | No request without support | fact | CH11/sva/core_sva.sv | a_no_bad_memory |
| 7 | RTL (4, implementation) | Write = accept and request | fact | CH11/rtl/edurv32_singlecycle_core.sv | assign mem_write_o    = accept && write_raw; |
| 8 | Result table (5, evidence) | The stop programs pass in two simulators | fact | evidence/CH11/results.csv | RTL11-004 Stops,"simulation, icarus",PASS |
| 9 | Defect table (5, evidence) | Without the gate the test fails | fact | evidence/CH11/defects.csv | Store write without any gate,PASS,FAIL,PASS |
| 10 | RTL trace (5, evidence) | The misaligned store shows no write | fact | evidence/CH11/trace_stops_rtl.csv | misaligned_store |

Backward: trace (10), result (8), RTL (7), model (5), requirement (1), decision (2). Forward: the same links in the other direction. Graph: `evidence/CH12/captures/trace_graph.png`.

| Item | Statement | Kind | Source | Anchor |
|---|---|---|---|---|
| Contradiction | The port list of book section 11.4.2 gives mem_write_o 32 bits; documents 3 and 7 use one bit | fact | CH12/sources/book_11_4_2_ports.csv | mem_write_o,out,32 |
| Missing link | The project has no written user need. The chain starts at the requirement | gap | - | |
| Missing link | The decision records are proposals; a second person has not reviewed them | gap | - | |
| Claim that is refused | "The core can never write by mistake." Simulation covers the programs that were run. A formal proof does not exist | gap | - | |
| Claim that is refused | "The core is ready for a chip." There is no timing, no layout and no board result | gap | - | |

## Questions and answers

| Question | Answer | Kind | Source | Anchor |
|---|---|---|---|---|
| Why is document 1 stronger than document 7? | The requirement says what must be true. The RTL only shows what was built | inference | requirements/adr/ADR-CH12-001.md | |
| How do you know that the test can fail? | The defect was tried and was found | fact | evidence/CH11/defects.csv | Store write without any gate,PASS,FAIL,PASS |
| What if the model and the RTL have the same error? | The model was compared with Spike, which is made by other people | fact | evidence/CH11/regression.log | random programs on Spike: 60 programs |
| Does Spike cover the stop policy? | No. The stop policy is a decision of this project | fact | requirements/adr/ADR-CH11-001.md | keeps the PC, writes nothing |

The written defense is complete. An oral defense by the participant has not been held.
