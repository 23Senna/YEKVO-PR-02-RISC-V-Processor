// Contents of the four stage boundaries. The valid bit of each boundary is kept by edurv32_pipe_reg.
package edurv32_pipe_pkg;
  typedef struct packed {
    logic [31:0] pc;
    logic [31:0] instr;
  } if_id_t;

  typedef struct packed {
    logic [31:0] pc;
    logic [31:0] instr;
    logic [31:0] rs1_value;
    logic [31:0] rs2_value;
    logic [31:0] imm;
    logic [4:0]  rd;
    logic [3:0]  alu_op;
    logic [1:0]  a_sel;
    logic        b_sel;
    logic [1:0]  wb_sel;
    logic        rf_write;
    logic        is_branch;
    logic        is_jal;
    logic        is_jalr;
    logic [2:0]  funct3;
    logic        is_load;
    logic        is_store;
    logic [1:0]  mem_size;
    logic        load_unsigned;
    logic        base_supported;   // Chapter 9 status
    logic        base_deferred;
    logic        base_illegal;
    logic        mem_supported;    // Chapter 10 status
    logic        mem_illegal;
    logic        internal_illegal;
  } id_ex_t;

  typedef struct packed {
    logic [31:0] pc;
    logic [31:0] instr;
    logic [31:0] result;           // value for rd, or the effective address
    logic [31:0] store_data;
    logic [31:0] next_pc;
    logic [4:0]  rd;
    logic        rf_write;
    logic        is_load;
    logic        is_store;
    logic [1:0]  mem_size;
    logic        load_unsigned;
    logic        base_supported;
    logic        base_deferred;
    logic        base_illegal;
    logic        mem_supported;
    logic        mem_illegal;
    logic        internal_illegal;
    logic        target_misaligned;
  } ex_mem_t;

  typedef struct packed {
    logic [31:0] pc;
    logic [31:0] instr;
    logic [31:0] data;             // final value for rd
    logic [31:0] next_pc;
    logic [4:0]  rd;
    logic        rf_write;
    logic        store;
    logic [31:0] store_addr;
    logic [31:0] store_data;
    logic [3:0]  store_strobe;
    logic        supported;
    logic        deferred;
    logic        illegal;
    logic        access_misaligned;
    logic        target_misaligned;
  } mem_wb_t;
endpackage
