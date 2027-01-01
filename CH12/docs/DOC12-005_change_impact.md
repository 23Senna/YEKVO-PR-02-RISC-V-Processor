# DOC12-005 Change request CR-CH12-001

Proposal: use write-back selector code 3 for load data. The second load selector of Chapter 10 would disappear.

| Item | Content | Kind | Source | Anchor |
|---|---|---|---|---|
| Frozen rule | Code 3 is reserved | fact | requirements/hds/HDS-CH11.md | Write-back code 3 stays reserved |
| Frozen table | Code 3 is not supported | fact | requirements/interfaces/CH08_interfaces.md | wb_sel \| 3 \| Not supported: output 0 and illegal |
| Earlier decision | The same idea was an alternative in Chapter 10 and was not chosen | fact | requirements/adr/ADR-CH10-001.md | (1) Use wb_sel code 3 for memory. |
| Benefit | One selector less in the load path | inference | CH11/rtl/edurv32_singlecycle_core.sv | |
| Cost | 28 files change, 9 are tested again, 2 frozen records need a new record | inference | CH12/docs/impact_matrix.csv | |
| Compatibility | Every block that reads code 3 as illegal becomes wrong | inference | CH08/sva/select_sva.sv | |
| Timing benefit | Not measured | gap | - | |
| Regression needed | Chapters 8 to 11 completely, and every later chapter | recommendation | CH12/docs/impact_matrix.csv | |
| Decision | Reject. The function works today, and the benefit is not measured | recommendation | requirements/adr/ADR-CH10-001.md | |

The decision is a proposal. The participant must accept or change it.

Evidence that would reopen it: a timing report in which the second selector is on the critical path.
