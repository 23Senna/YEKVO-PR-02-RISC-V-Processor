# DOC12-001 Document card for an unknown artifact

The artifact was given as a compressed file without a description. Its role was found from its content.

| Field | Content | Kind | Source | Anchor |
|---|---|---|---|---|
| Local ID | U-01 | inference | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | |
| Title | Library RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | library(RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C) |
| Type and layer | Timing library of a memory macro. Layer 1, normative: a rule from the process owner that this project cannot change | inference | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | |
| Revision | 1.0.0 | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | revision        : 1.0.0 |
| Date | 21 August 2025 | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | date            : "Thu Aug 21 20:48:22 2025" |
| Status | Not stated in the file | gap | - | |
| Owner | IHP | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | comment         : "IHP Microelectronics GmbH, 2023" |
| Scope | Timing, power and area of one macro at 1.20 V and 25 degrees | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | operating_conditions("typ_1p20V_25C") |
| Upstream | The circuit of the macro | inference | PDK:cdl/RM_IHPSG13_1P_1024x32_c2_bm_bist.cdl | |
| Downstream | Synthesis and timing analysis of a chip that uses the macro | inference | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | |
| Claim 1 | The output changes after a rising clock edge | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | timing_type   : rising_edge |
| Claim 2 | The address must be stable before the clock edge | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | timing_type     : setup_rising |
| Claim 3 | The area is 140182.6944 | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | area        : 140182.6944 |
| Verification | Compare with the datasheet, the layout view and the behaviour model (SYS12-005) | inference | CH12/toolchain/sram_package.py | |
| Confidentiality | Public, Apache License 2.0 | fact | PDK:lib/RM_IHPSG13_1P_1024x32_c2_bm_bist_typ_1p20V_25C.lib.gz | Licensed under the Apache License, Version 2.0 |
| Freshness | Unknown: a newer release may exist | gap | - | |
| Open question | The comment says 2023, the date says 2025. Which one is the age of the data? | gap | - | |

**Why this layer.** The file has no requirement and no design decision of this project. It gives measured or calculated properties of a part that the process owner supplies: delays, setup times, power and area at one corner. A project that uses the macro must accept these values. It cannot edit them. For this project the file therefore has the role of an external rule, although it is made by a tool.

**What it cannot support.** The file does not show that the memory stores correct data, because it has no function test. It also says nothing about other voltages or temperatures than 1.20 V and 25 degrees, and nothing about the clock speed of a processor. Those claims need a functional simulation, the other corner files and a timing analysis of the complete design.
