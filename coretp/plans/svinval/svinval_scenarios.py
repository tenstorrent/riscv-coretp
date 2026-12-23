# SPDX-FileCopyrightText: © 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

from coretp import TestPlan, TestScenario, TestEnvCfg
from coretp.rv_enums import PagingMode, PageSize, PageFlags, PrivilegeMode, ExceptionCause, PteLevel
from coretp.step import (
    TestStep,
    Comment,
    Memory,
    Load,
    Store,
    CodePage,
    Arithmetic,
    CsrWrite,
    CsrRead,
    AssertException,
    AssertEqual,
    AssertNotEqual,
    Call,
    LoadImmediateStep,
    ModifyPte,
    MemAccess,
    ReadPTE,
    WritePTE,
    Hart,
    HartExit,
    Directive,
    SupervisorCode,
)

from . import svinval_scenario
from ..paging.paging_scenarios import asid_with_reserved_bits, retargeted_page_steps


@svinval_scenario
def SID_SVINVAL_01_02_opcode_coverage_S():
    """
    SINVAL.VMA - All variants, SFENCE.W.INVAL, SFENCE.INVAL.IR
    Test all SVINVAL instruction variants in appropriate privilege modes and paging modes.
    """
    comment_1 = Comment(comment="Test SINVAL.VMA variants (S-mode, various paging modes)")
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE, modify=True)
    sinval_vma_basic_src1 = LoadImmediateStep(imm=mem)
    sinval_vma_basic = Arithmetic(op="sinval.vma", src1=sinval_vma_basic_src1, src2=0)
    comment_2 = Comment(comment="Test SFENCE.W.INVAL and SFENCE.INVAL.IR (all privilege modes)")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    comment_3 = Comment(comment="Simple assertion to verify execution")
    one = LoadImmediateStep(imm=1)
    assert_success = AssertEqual(src1=one, src2=one)

    return TestScenario.from_steps(
        id="1",
        name="SID_SVINVAL_01_opcode_coverage",
        description="SINVAL.VMA - All variants, SFENCE.W.INVAL, SFENCE.INVAL.IR opcode coverage",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S]),
        steps=[
            comment_1,
            mem,
            sinval_vma_basic_src1,
            sinval_vma_basic,
            comment_2,
            sfence_w_inval,
            sfence_inval_ir,
            comment_3,
            one,
            assert_success,
        ],
    )


@svinval_scenario
def SID_SVINVAL_01_02_opcode_coverage_U():
    """
    SINVAL.VMA - All variants, SFENCE.W.INVAL, SFENCE.INVAL.IR
    Test all SVINVAL instruction variants in appropriate privilege modes and paging modes.
    """
    comment_1 = Comment(comment="Test SFENCE.W.INVAL and SFENCE.INVAL.IR (all privilege modes)")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    assert_sfence_w_inval = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sfence_w_inval])
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")
    assert_sfence_inval_ir = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sfence_inval_ir])

    return TestScenario.from_steps(
        id="1",
        name="SID_SVINVAL_01_opcode_coverage",
        description="SINVAL.VMA - All variants, SFENCE.W.INVAL, SFENCE.INVAL.IR opcode coverage",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[False]),
        steps=[
            comment_1,
            assert_sfence_w_inval,
            assert_sfence_inval_ir,
        ],
    )


@svinval_scenario
def SID_SVINVAL_03_invalidation_sequence_1():
    """
    SINVAL.VMA invalidation sequence-1:
    1. Modify PTE of VA1:PA
    2. SFENCE.W.INVAL
    3. SINVAL.VMA
    4. SFENCE.INVAL.IR
    5. access VA1 to see updated pte value
    """
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ,
        exclude_flags=PageFlags.WRITE,
        modify=True,
    )

    comment_1 = Comment(comment="Random read to bring PTE into TLB")
    random_load = Load(memory=mem)

    comment_2 = Comment(comment="Exception check on random store (should fault - no W bit)")
    random_store_val = LoadImmediateStep(imm=0xDEAD)
    random_store = Store(memory=mem, value=random_store_val)
    assert_store_fault_1 = AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[random_store])

    comment_3 = Comment(comment="ReadPTE (leaf), set W bit to 1, write it back with WritePTE")
    read_leaf_pte_1 = ReadPTE(memory=mem, level=PteLevel.LEAF)
    hold_for_comparison = Arithmetic(op="mv", src1=read_leaf_pte_1)
    comment_4 = Comment(comment="W bit is bit 2")
    w_bit_mask = LoadImmediateStep(imm=1 << 2)
    pte_with_w = Arithmetic(op="or", src1=read_leaf_pte_1, src2=w_bit_mask)
    write_leaf_pte = WritePTE(memory=mem, src=pte_with_w, level=PteLevel.LEAF)

    comment_6 = Comment(comment="2. SFENCE.W.INVAL")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")

    comment_7 = Comment(comment="3. SINVAL.VMA")
    sinval_vma_src1 = LoadImmediateStep(imm=mem)
    sinval_vma = Arithmetic(op="sinval.vma", src1=sinval_vma_src1, src2=0)
    comment_8 = Comment(comment="4. SFENCE.INVAL.IR")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    comment_9 = Comment(comment="Verify page table is properly invalidated with a store")
    verify_store = Store(memory=mem, value=random_store_val)

    read_leaf_pte_3 = ReadPTE(memory=mem, level=PteLevel.LEAF)
    mv_store_3 = Arithmetic(op="mv", src1=read_leaf_pte_3)

    assert_not_equal = AssertNotEqual(src1=hold_for_comparison, src2=mv_store_3)

    return TestScenario.from_steps(
        id="3",
        name="SID_SVINVAL_03_invalidation_sequence_1",
        description="SINVAL.VMA invalidation sequence-1 with PTE modification",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S]),
        steps=[
            mem,
            comment_1,
            random_load,
            comment_2,
            random_store_val,
            assert_store_fault_1,
            comment_3,
            read_leaf_pte_1,
            hold_for_comparison,
            comment_4,
            w_bit_mask,
            pte_with_w,
            write_leaf_pte,
            comment_6,
            sfence_w_inval,
            comment_7,
            sinval_vma_src1,
            sinval_vma,
            comment_8,
            sfence_inval_ir,
            comment_9,
            verify_store,
            read_leaf_pte_3,
            mv_store_3,
            assert_not_equal,
        ],
    )


@svinval_scenario
def SID_SVINVAL_04_invalidation_sequence_2_multiple_vas():
    """
    SINVAL.VMA invalidation sequence-2 with multiple VAs:
    1. Modify PTE of VA1:PA1, VA2:PA2, VA3:PA3 etc
    2. SFENCE.W.INVAL
    3. SINVAL.VMA_VA to all modified PTEs
    4. SFENCE.INVAL.IR
    5. access VA1, VA2, VA3 to see updated pte value
    """
    mem1 = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ, exclude_flags=PageFlags.WRITE, modify=True, or_mask="0x1000")
    mem2 = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ, exclude_flags=PageFlags.WRITE, modify=True, or_mask="0x2000")
    mem3 = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ, exclude_flags=PageFlags.WRITE, modify=True, or_mask="0x4000")

    comment_1 = Comment(comment="Random reads to bring PTEs into TLB")
    random_load_1 = Load(memory=mem1)
    random_load_2 = Load(memory=mem2)
    random_load_3 = Load(memory=mem3)

    comment_2 = Comment(comment="Exception checks on random stores (should fault - no W bit)")
    random_store_val = LoadImmediateStep(imm=0xDEAD)
    random_store_1 = Store(memory=mem1, value=random_store_val)
    assert_store_fault_1 = AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[random_store_1])
    random_store_2 = Store(memory=mem2, value=random_store_val)
    assert_store_fault_2 = AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[random_store_2])
    random_store_3 = Store(memory=mem3, value=random_store_val)
    assert_store_fault_3 = AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[random_store_3])

    comment_3 = Comment(comment="Read PTEs, set W bit to 1, write them back")
    comment_4 = Comment(comment="W bit is bit 2")

    read_leaf_pte_1 = ReadPTE(memory=mem1, level=PteLevel.LEAF)
    hold_for_comparison_1 = Arithmetic(op="mv", src1=read_leaf_pte_1)
    w_bit_mask_1 = LoadImmediateStep(imm=1 << 2)
    pte_with_w_1 = Arithmetic(op="or", src1=read_leaf_pte_1, src2=w_bit_mask_1)
    write_leaf_pte_1 = WritePTE(memory=mem1, src=pte_with_w_1, level=PteLevel.LEAF)

    read_leaf_pte_2 = ReadPTE(memory=mem2, level=PteLevel.LEAF)
    hold_for_comparison_2 = Arithmetic(op="mv", src1=read_leaf_pte_2)
    w_bit_mask_2 = LoadImmediateStep(imm=1 << 2)
    pte_with_w_2 = Arithmetic(op="or", src1=read_leaf_pte_2, src2=w_bit_mask_2)
    write_leaf_pte_2 = WritePTE(memory=mem2, src=pte_with_w_2, level=PteLevel.LEAF)

    read_leaf_pte_3 = ReadPTE(memory=mem3, level=PteLevel.LEAF)
    hold_for_comparison_3 = Arithmetic(op="mv", src1=read_leaf_pte_3)
    w_bit_mask_3 = LoadImmediateStep(imm=1 << 2)
    pte_with_w_3 = Arithmetic(op="or", src1=read_leaf_pte_3, src2=w_bit_mask_3)
    write_leaf_pte_3 = WritePTE(memory=mem3, src=pte_with_w_3, level=PteLevel.LEAF)

    comment_6 = Comment(comment="2. SFENCE.W.INVAL")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")

    comment_7 = Comment(comment="3. SINVAL.VMA for each VA")
    sinval_vma1_src1 = LoadImmediateStep(imm=mem1)
    sinval_vma1 = Arithmetic(op="sinval.vma", src1=sinval_vma1_src1, src2=0)
    sinval_vma2_src1 = LoadImmediateStep(imm=mem2)
    sinval_vma2 = Arithmetic(op="sinval.vma", src1=sinval_vma2_src1, src2=0)
    sinval_vma3_src1 = LoadImmediateStep(imm=mem3)
    sinval_vma3 = Arithmetic(op="sinval.vma", src1=sinval_vma3_src1, src2=0)

    comment_8 = Comment(comment="4. SFENCE.INVAL.IR")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    comment_9 = Comment(comment="Verify page tables are properly invalidated with stores")
    verify_store_1 = Store(memory=mem1, value=random_store_val)
    verify_store_2 = Store(memory=mem2, value=random_store_val)
    verify_store_3 = Store(memory=mem3, value=random_store_val)

    comment_10 = Comment(comment="5. Access all VAs")
    post_read_leaf_pte_1 = ReadPTE(memory=mem1, level=PteLevel.LEAF)
    post_mv_store_1 = Arithmetic(op="mv", src1=post_read_leaf_pte_1)
    post_read_leaf_pte_2 = ReadPTE(memory=mem2, level=PteLevel.LEAF)
    post_mv_store_2 = Arithmetic(op="mv", src1=post_read_leaf_pte_2)
    post_read_leaf_pte_3 = ReadPTE(memory=mem3, level=PteLevel.LEAF)
    post_mv_store_3 = Arithmetic(op="mv", src1=post_read_leaf_pte_3)

    assert_not_equal_1 = AssertNotEqual(src1=hold_for_comparison_1, src2=post_mv_store_1)
    assert_not_equal_2 = AssertNotEqual(src1=hold_for_comparison_2, src2=post_mv_store_2)
    assert_not_equal_3 = AssertNotEqual(src1=hold_for_comparison_3, src2=post_mv_store_3)

    return TestScenario.from_steps(
        id="4",
        name="SID_SVINVAL_04_invalidation_sequence_2_multiple_vas",
        description="SINVAL.VMA invalidation sequence-2 with multiple VAs",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S]),
        steps=[
            mem1,
            mem2,
            mem3,
            comment_1,
            random_load_1,
            random_load_2,
            random_load_3,
            comment_2,
            random_store_val,
            assert_store_fault_1,
            assert_store_fault_2,
            assert_store_fault_3,
            comment_3,
            comment_4,
            read_leaf_pte_1,
            hold_for_comparison_1,
            w_bit_mask_1,
            pte_with_w_1,
            write_leaf_pte_1,
            read_leaf_pte_2,
            hold_for_comparison_2,
            w_bit_mask_2,
            pte_with_w_2,
            write_leaf_pte_2,
            read_leaf_pte_3,
            hold_for_comparison_3,
            w_bit_mask_3,
            pte_with_w_3,
            write_leaf_pte_3,
            comment_6,
            sfence_w_inval,
            comment_7,
            sinval_vma1_src1,
            sinval_vma1,
            sinval_vma2_src1,
            sinval_vma2,
            sinval_vma3_src1,
            sinval_vma3,
            comment_8,
            sfence_inval_ir,
            comment_9,
            verify_store_1,
            verify_store_2,
            verify_store_3,
            comment_10,
            post_read_leaf_pte_1,
            post_mv_store_1,
            post_read_leaf_pte_2,
            post_mv_store_2,
            post_read_leaf_pte_3,
            post_mv_store_3,
            assert_not_equal_1,
            assert_not_equal_2,
            assert_not_equal_3,
        ],
    )


@svinval_scenario
def SID_SVINVAL_05_non_consecutive_invalidation():
    """
    SINVAL.VMA invalidation with non-consecutive instructions.
    Ensure SFENCE.W.INVAL, SINVAL.VMA, and SFENCE.INVAL.IR need not be consecutive.
    """
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ,
        exclude_flags=PageFlags.WRITE,
        modify=True,
    )

    comment_1 = Comment(comment="Random read to bring PTE into TLB")
    random_load = Load(memory=mem)

    comment_2 = Comment(comment="Exception check on random store (should fault - no W bit)")
    random_store_val = LoadImmediateStep(imm=0xDEAD)
    random_store = Store(memory=mem, value=random_store_val)
    assert_store_fault_1 = AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[random_store])

    comment_3 = Comment(comment="ReadPTE (leaf), set W bit to 1, write it back with WritePTE")
    read_leaf_pte = ReadPTE(memory=mem, level=PteLevel.LEAF)
    hold_for_comparison = Arithmetic(op="mv", src1=read_leaf_pte)
    comment_4 = Comment(comment="W bit is bit 2")
    w_bit_mask = LoadImmediateStep(imm=1 << 2)
    pte_with_w = Arithmetic(op="or", src1=read_leaf_pte, src2=w_bit_mask)
    write_leaf_pte = WritePTE(memory=mem, src=pte_with_w, level=PteLevel.LEAF)

    comment_6 = Comment(comment="2. SFENCE.W.INVAL followed by random ops")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    random_arithmetic = Arithmetic()

    comment_7 = Comment(comment="3. SINVAL.VMA")
    sinval_vma_src1 = LoadImmediateStep(imm=mem)
    sinval_vma = Arithmetic(op="sinval.vma", src1=sinval_vma_src1, src2=0)

    comment_8 = Comment(comment="4. Random ops followed by SFENCE.INVAL.IR")
    random_arithmetic_2 = Arithmetic()
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    comment_9 = Comment(comment="Verify page table is properly invalidated with a store")
    verify_store = Store(memory=mem, value=random_store_val)

    comment_10 = Comment(comment="5. Access VA1")
    read_leaf_pte_2 = ReadPTE(memory=mem, level=PteLevel.LEAF)
    mv_store_2 = Arithmetic(op="mv", src1=read_leaf_pte_2)

    assert_not_equal = AssertNotEqual(src1=hold_for_comparison, src2=mv_store_2)

    return TestScenario.from_steps(
        id="5",
        name="SID_SVINVAL_05_non_consecutive_invalidation",
        description="SINVAL.VMA invalidation with non-consecutive instructions",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S]),
        steps=[
            mem,
            comment_1,
            random_load,
            comment_2,
            random_store_val,
            assert_store_fault_1,
            comment_3,
            read_leaf_pte,
            hold_for_comparison,
            comment_4,
            w_bit_mask,
            pte_with_w,
            write_leaf_pte,
            comment_6,
            sfence_w_inval,
            random_arithmetic,
            comment_7,
            sinval_vma_src1,
            sinval_vma,
            comment_8,
            random_arithmetic_2,
            sfence_inval_ir,
            comment_9,
            verify_store,
            comment_10,
            read_leaf_pte_2,
            mv_store_2,
            assert_not_equal,
        ],
    )


@svinval_scenario
def SID_SVINVAL_06_fault_in_usermode():
    """
    SINVAL.VMA in usermode should fault with ILLEGAL_INSTRUCTION exception.
    """
    comment_1 = Comment(comment="SINVAL.VMA in U-mode should fault")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE,
        modify=True,
    )
    sinval_instr_src1 = LoadImmediateStep(imm=mem)
    sinval_instr = Arithmetic(op="sinval.vma", src1=sinval_instr_src1, src2=0)
    assert_fault = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sinval_instr])

    return TestScenario.from_steps(
        id="6",
        name="SID_SVINVAL_06_fault_in_usermode",
        description="SINVAL.VMA in usermode should fault",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            sinval_instr_src1,
            assert_fault,
        ],
    )


@svinval_scenario
def SID_SVINVAL_07_fault_in_smode_with_tvm():
    """
    SINVAL.VMA in S-mode when mstatus.TVM=1 should fault.
    """
    comment_1 = Comment(comment="Set mstatus.TVM=1 (bit 20)")
    set_tvm = CsrWrite(csr_name="mstatus", set_mask=1 << 20)

    comment_2 = Comment(comment="SINVAL.VMA should fault")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE,
        modify=True,
    )
    sinval_instr_src1 = LoadImmediateStep(imm=mem)
    sinval_instr = Arithmetic(op="sinval.vma", src1=sinval_instr_src1, src2=0)
    assert_fault = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sinval_instr])

    return TestScenario.from_steps(
        id="7",
        name="SID_SVINVAL_07_fault_in_smode_with_tvm",
        description="SINVAL.VMA in S-mode when mstatus.TVM=1 should fault",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S], virtualized=[False]),
        steps=[
            comment_1,
            set_tvm,
            comment_2,
            mem,
            sinval_instr_src1,
            assert_fault,
        ],
    )


@svinval_scenario
def SID_SVINVAL_08_fault_sfence_w_inval_sfence_inval_ir():
    """
    SFENCE.W.INVAL and SFENCE.INVAL.IR should fault in U-mode.
    """

    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    assert_sfence_w_inval = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sfence_w_inval])
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")
    assert_sfence_inval_ir = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sfence_inval_ir])

    return TestScenario.from_steps(
        id="8",
        name="SID_SVINVAL_08_no_fault_sfence_w_inval_sfence_inval_ir",
        description="SFENCE.W.INVAL/SFENCE.INVAL.IR should fault in U-mode",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[False]),
        steps=[
            assert_sfence_w_inval,
            assert_sfence_inval_ir,
        ],
    )


@svinval_scenario
def SID_SVINVAL_09_tvm_sfence_sinval_sfence_flow():
    """
    Test SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR flow with mstatus.TVM=1.
    SINVAL.VMA should fault as ILLEGAL_INSTRUCTION in S-mode when TVM is set.
    SFENCE.W.INVAL and SFENCE.INVAL.IR should NOT fault.
    """
    comment_1 = Comment(comment="Set mstatus.TVM=1 (bit 20)")
    set_tvm = CsrWrite(csr_name="mstatus", set_mask=1 << 20)

    comment_2 = Comment(comment="SFENCE.W.INVAL should not fault with TVM=1")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")

    comment_3 = Comment(comment="SINVAL.VMA should fault with TVM=1 in S-mode")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE,
        modify=True,
    )
    sinval_instr_src1 = LoadImmediateStep(imm=mem)
    sinval_instr = Arithmetic(op="sinval.vma", src1=sinval_instr_src1, src2=0)
    assert_fault = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[sinval_instr])

    comment_4 = Comment(comment="SFENCE.INVAL.IR should not fault with TVM=1")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    return TestScenario.from_steps(
        id="9",
        name="SID_SVINVAL_09_tvm_sfence_sinval_sfence_flow",
        description="SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR flow with mstatus.TVM=1",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S], virtualized=[False]),
        steps=[
            comment_1,
            set_tvm,
            comment_2,
            sfence_w_inval,
            comment_3,
            mem,
            sinval_instr_src1,
            assert_fault,
            comment_4,
            sfence_inval_ir,
        ],
    )


@svinval_scenario
def SID_SVINVAL_10_bare_metal_sfence_sinval_sfence_flow():
    """
    Test SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR flow in Bare Metal mode.
    No exceptions expected.
    """
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE,
        modify=True,
    )

    comment_1 = Comment(comment="SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR in Bare Metal")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    sinval_vma_src1 = LoadImmediateStep(imm=mem)
    sinval_vma = Arithmetic(op="sinval.vma", src1=sinval_vma_src1, src2=0)
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    comment_2 = Comment(comment="Simple assertion to verify execution")
    one = LoadImmediateStep(imm=1)
    assert_success = AssertEqual(src1=one, src2=one)

    return TestScenario.from_steps(
        id="10",
        name="SID_SVINVAL_10_bare_metal_sfence_sinval_sfence_flow",
        description="SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR flow in Bare Metal mode",
        env=TestEnvCfg(paging_modes=[PagingMode.DISABLED], priv_modes=[PrivilegeMode.S]),
        steps=[
            mem,
            comment_1,
            sfence_w_inval,
            sinval_vma_src1,
            sinval_vma,
            sfence_inval_ir,
            comment_2,
            one,
            assert_success,
        ],
    )


@svinval_scenario
def SID_SVINVAL_11_mmode_sfence_sinval_sfence_flow():
    """
    Test SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR flow in Machine mode.
    No exceptions expected in M-mode.
    """
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE,
        modify=True,
    )

    comment_1 = Comment(comment="SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR in M-mode")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    sinval_vma_src1 = LoadImmediateStep(imm=mem)
    sinval_vma = Arithmetic(op="sinval.vma", src1=sinval_vma_src1, src2=0)
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    comment_2 = Comment(comment="Simple assertion to verify execution")
    one = LoadImmediateStep(imm=1)
    assert_success = AssertEqual(src1=one, src2=one)

    return TestScenario.from_steps(
        id="11",
        name="SID_SVINVAL_11_mmode_sfence_sinval_sfence_flow",
        description="SFENCE.W.INVAL -> SINVAL.VMA -> SFENCE.INVAL.IR flow in Machine mode",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.M]),
        steps=[
            mem,
            comment_1,
            sfence_w_inval,
            sinval_vma_src1,
            sinval_vma,
            sfence_inval_ir,
            comment_2,
            one,
            assert_success,
        ],
    )


@svinval_scenario
def SID_SVINVAL_12_sinval_vma_opcode_x0_nonx0():
    """
    SINVAL.VMA opcode coverage: rs1=x0, rs2=non-x0 (ASID-based invalidation).
    Wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR sequence.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE)
    load_immediate_asid = LoadImmediateStep(imm=0x1)

    comment_1 = Comment(comment="SFENCE.W.INVAL")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")

    comment_2 = Comment(comment="sinval.vma x0, rs2 (ASID-based invalidation)")
    sinval_vma = Arithmetic(op="sinval.vma", src1=0, src2=load_immediate_asid)

    comment_3 = Comment(comment="SFENCE.INVAL.IR")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    return TestScenario.from_steps(
        id="12",
        name="SID_SVINVAL_12_sinval_vma_opcode_x0_nonx0",
        description="SINVAL.VMA opcode coverage: rs1=x0, rs2=non-x0 (ASID-based)",
        env=TestEnvCfg(
            priv_modes=[PrivilegeMode.S],
            paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57],
        ),
        steps=[
            mem,
            load_immediate_asid,
            comment_1,
            sfence_w_inval,
            comment_2,
            sinval_vma,
            comment_3,
            sfence_inval_ir,
        ],
    )


@svinval_scenario
def SID_SVINVAL_13_sinval_vma_opcode_nonx0_x0():
    """
    SINVAL.VMA opcode coverage: rs1=non-x0, rs2=x0 (VA-based invalidation).
    Wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR sequence.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE)

    comment_1 = Comment(comment="SFENCE.W.INVAL")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")

    comment_2 = Comment(comment="sinval.vma rs1, x0 (VA-based invalidation)")
    sinval_vma_src1 = LoadImmediateStep(imm=mem)
    sinval_vma = Arithmetic(op="sinval.vma", src1=sinval_vma_src1, src2=0)

    comment_3 = Comment(comment="SFENCE.INVAL.IR")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    return TestScenario.from_steps(
        id="13",
        name="SID_SVINVAL_13_sinval_vma_opcode_nonx0_x0",
        description="SINVAL.VMA opcode coverage: rs1=non-x0, rs2=x0 (VA-based)",
        env=TestEnvCfg(
            priv_modes=[PrivilegeMode.S],
            paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57],
        ),
        steps=[
            mem,
            comment_1,
            sfence_w_inval,
            comment_2,
            sinval_vma_src1,
            sinval_vma,
            comment_3,
            sfence_inval_ir,
        ],
    )


@svinval_scenario
def SID_SVINVAL_14_sinval_vma_opcode_nonx0_nonx0():
    """
    SINVAL.VMA opcode coverage: rs1=non-x0, rs2=non-x0 (VA+ASID-based invalidation).
    Wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR sequence.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE)
    load_immediate_asid = LoadImmediateStep(imm=0x1)

    comment_1 = Comment(comment="SFENCE.W.INVAL")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")

    comment_2 = Comment(comment="sinval.vma rs1, rs2 (VA+ASID-based invalidation)")
    sinval_vma_src1 = LoadImmediateStep(imm=mem)
    sinval_vma = Arithmetic(op="sinval.vma", src1=sinval_vma_src1, src2=load_immediate_asid)

    comment_3 = Comment(comment="SFENCE.INVAL.IR")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    return TestScenario.from_steps(
        id="14",
        name="SID_SVINVAL_14_sinval_vma_opcode_nonx0_nonx0",
        description="SINVAL.VMA opcode coverage: rs1=non-x0, rs2=non-x0 (VA+ASID-based)",
        env=TestEnvCfg(
            priv_modes=[PrivilegeMode.S],
            paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57],
        ),
        steps=[
            mem,
            load_immediate_asid,
            comment_1,
            sfence_w_inval,
            comment_2,
            sinval_vma_src1,
            sinval_vma,
            comment_3,
            sfence_inval_ir,
        ],
    )


@svinval_scenario
def SID_SVINVAL_15_sinval_vma_opcode_x0_x0():
    """
    SINVAL.VMA opcode coverage: rs1=x0, rs2=x0 (VA+ASID-based invalidation).
    Wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR sequence.
    """
    comment_1 = Comment(comment="SFENCE.W.INVAL")
    sfence_w_inval = Arithmetic(op="sfence.w.inval")
    comment_2 = Comment(comment="sinval.vma x0, x0 (VA+ASID-based invalidation)")
    sinval_vma = Directive(directive="sinval.vma x0, x0")
    comment_3 = Comment(comment="SFENCE.INVAL.IR")
    sfence_inval_ir = Arithmetic(op="sfence.inval.ir")

    return TestScenario.from_steps(
        id="15",
        name="SID_SVINVAL_15_sinval_vma_opcode_x0_x0",
        description="SINVAL.VMA opcode coverage: rs1=x0, rs2=x0 (VA+ASID-based)",
        env=TestEnvCfg(
            priv_modes=[PrivilegeMode.S],
            paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57],
        ),
        steps=[
            comment_1,
            sfence_w_inval,
            comment_2,
            sinval_vma,
            comment_3,
            sfence_inval_ir,
        ],
    )


# HINVAL.VVMA / HINVAL.GVMA mirrors of the SINVAL.VMA scenarios above.
# PTE-modifying scenarios run on a VS-mode (V=1) base and issue the invalidation from HS-mode.

W_BIT = 1 << 2
TVM_BIT = 1 << 20  # mstatus.TVM


def _vs_env() -> TestEnvCfg:
    return TestEnvCfg(
        paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57],
        g_paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57],
        priv_modes=[PrivilegeMode.S],
        virtualized=[True],
        page_sizes=[PageSize.SIZE_4K],
    )


def _hs_env() -> TestEnvCfg:
    return TestEnvCfg(paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57], priv_modes=[PrivilegeMode.S], virtualized=[False])


def _gpa_shifted(mem: Memory) -> list:
    """HINVAL.GVMA rs1 (GPA >> 2) for ``mem``: the VS leaf PTE's PPN << 10. Last step holds the value."""
    vs_leaf_pte = ReadPTE(memory=mem, level=PteLevel.LEAF)
    ppn_field = Arithmetic(op="srli", src1=vs_leaf_pte, src2=10)
    ppn_mask = LoadImmediateStep(imm=0xFFFFFFFFFFF)
    ppn = Arithmetic(op="and", src1=ppn_field, src2=ppn_mask)
    gpa_shifted = Arithmetic(op="slli", src1=ppn, src2=10)
    return [vs_leaf_pte, ppn_field, ppn_mask, ppn, gpa_shifted]


def _vs_ro_mem(**kwargs) -> Memory:
    """VS-stage read-only page (W=0), G-stage fully permissive."""
    return Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.ACCESSED | PageFlags.DIRTY,
        exclude_flags=PageFlags.WRITE,
        leaf_gleaf_flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.ACCESSED | PageFlags.DIRTY,
        modify=True,
        **kwargs,
    )


def _g_ro_mem(**kwargs) -> Memory:
    """G-stage read-only page (W=0), VS-stage fully permissive."""
    return Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.ACCESSED | PageFlags.DIRTY,
        leaf_gleaf_flags=PageFlags.VALID | PageFlags.READ | PageFlags.ACCESSED | PageFlags.DIRTY,
        leaf_gleaf_exclude_flags=PageFlags.WRITE,
        modify_leaf=True,
        **kwargs,
    )


def _set_w_steps(mem: Memory, g_stage: bool) -> tuple[list, Arithmetic]:
    """Read the VS (or G) leaf PTE, set W, write it back. Returns (steps, copy of the original PTE)."""
    level = PteLevel.FINAL if g_stage else PteLevel.LEAF
    g_level = PteLevel.LEAF if g_stage else None
    leaf_pte = ReadPTE(memory=mem, level=level, g_level=g_level)
    original = Arithmetic(op="mv", src1=leaf_pte)
    w_bit_mask = LoadImmediateStep(imm=W_BIT)
    pte_with_w = Arithmetic(op="or", src1=leaf_pte, src2=w_bit_mask)
    write_pte = WritePTE(memory=mem, src=pte_with_w, level=level, g_level=g_level)
    return [leaf_pte, original, w_bit_mask, pte_with_w, write_pte], original


def _pte_changed_steps(mem: Memory, original: Arithmetic, g_stage: bool) -> list:
    level = PteLevel.FINAL if g_stage else PteLevel.LEAF
    g_level = PteLevel.LEAF if g_stage else None
    leaf_pte = ReadPTE(memory=mem, level=level, g_level=g_level)
    current = Arithmetic(op="mv", src1=leaf_pte)
    return [leaf_pte, current, AssertNotEqual(src1=original, src2=current)]


@svinval_scenario
def SID_SVINVAL_16_hinval_opcode_coverage_HS():
    """
    HINVAL.VVMA, HINVAL.GVMA with SFENCE.W.INVAL, SFENCE.INVAL.IR in HS-mode.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE, modify=True)
    addr = LoadImmediateStep(imm=mem)
    one = LoadImmediateStep(imm=1)

    return TestScenario.from_steps(
        id="16",
        name="SID_SVINVAL_16_hinval_opcode_coverage_HS",
        description="HINVAL.VVMA, HINVAL.GVMA, SFENCE.W.INVAL, SFENCE.INVAL.IR opcode coverage in HS-mode",
        env=_hs_env(),
        steps=[
            mem,
            addr,
            Comment(comment="SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR"),
            Arithmetic(op="sfence.w.inval"),
            Arithmetic(op="hinval.vvma", src1=addr, src2=0),
            Arithmetic(op="hinval.gvma", src1=addr, src2=0),
            Arithmetic(op="sfence.inval.ir"),
            one,
            AssertEqual(src1=one, src2=one),
        ],
    )


@svinval_scenario
def SID_SVINVAL_17_hinval_vvma_invalidation_sequence():
    """
    HINVAL.VVMA invalidation sequence:
    1. Modify VS-stage leaf PTE of VA1 (set W)
    2. SFENCE.W.INVAL (HS)
    3. HINVAL.VVMA VA1 (HS)
    4. SFENCE.INVAL.IR (HS)
    5. Store to VA1 succeeds with updated PTE
    """
    mem = _vs_ro_mem()
    store_val = LoadImmediateStep(imm=0xDEAD)
    set_w, original = _set_w_steps(mem, g_stage=False)
    va = LoadImmediateStep(imm=mem)

    return TestScenario.from_steps(
        id="17",
        name="SID_SVINVAL_17_hinval_vvma_invalidation_sequence",
        description="HINVAL.VVMA invalidation sequence with VS-stage PTE modification",
        env=_vs_env(),
        steps=[
            mem,
            Comment(comment="Load to bring the VS-stage translation into the TLB"),
            Load(memory=mem),
            Comment(comment="Store faults: VS-stage W=0"),
            store_val,
            AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[Store(memory=mem, value=store_val)]),
            Comment(comment="1. Set W in the VS-stage leaf PTE"),
            *set_w,
            va,
            Comment(comment="2-4. SFENCE.W.INVAL, HINVAL.VVMA, SFENCE.INVAL.IR from HS-mode"),
            SupervisorCode(code=[Arithmetic(op="sfence.w.inval"), Arithmetic(op="hinval.vvma", src1=va, src2=0), Arithmetic(op="sfence.inval.ir")]),
            Comment(comment="5. Store now succeeds"),
            Store(memory=mem, value=store_val),
            *_pte_changed_steps(mem, original, g_stage=False),
        ],
    )


@svinval_scenario
def SID_SVINVAL_18_hinval_gvma_invalidation_sequence():
    """
    HINVAL.GVMA invalidation sequence:
    1. Modify G-stage leaf PTE of GPA1 (set W)
    2. SFENCE.W.INVAL (HS)
    3. HINVAL.GVMA GPA1>>2 (HS)
    4. SFENCE.INVAL.IR (HS)
    5. Store to VA1 succeeds with updated G-stage PTE
    """
    mem = _g_ro_mem()
    store_val = LoadImmediateStep(imm=0xDEAD)
    set_w, original = _set_w_steps(mem, g_stage=True)
    gpa = _gpa_shifted(mem)

    return TestScenario.from_steps(
        id="18",
        name="SID_SVINVAL_18_hinval_gvma_invalidation_sequence",
        description="HINVAL.GVMA invalidation sequence with G-stage PTE modification",
        env=_vs_env(),
        steps=[
            mem,
            Comment(comment="Load to bring the two-stage translation into the TLB"),
            Load(memory=mem),
            Comment(comment="Store faults: G-stage W=0"),
            store_val,
            AssertException(cause=ExceptionCause.STORE_AMO_GUEST_PAGE_FAULT, code=[Store(memory=mem, value=store_val)]),
            Comment(comment="1. Set W in the G-stage leaf PTE"),
            *set_w,
            *gpa,
            Comment(comment="2-4. SFENCE.W.INVAL, HINVAL.GVMA, SFENCE.INVAL.IR from HS-mode (rs1 = GPA >> 2)"),
            SupervisorCode(code=[Arithmetic(op="sfence.w.inval"), Arithmetic(op="hinval.gvma", src1=gpa[-1], src2=0), Arithmetic(op="sfence.inval.ir")]),
            Comment(comment="5. Store now succeeds"),
            Store(memory=mem, value=store_val),
            *_pte_changed_steps(mem, original, g_stage=True),
        ],
    )


@svinval_scenario
def SID_SVINVAL_19_hinval_vvma_multiple_vas():
    """
    HINVAL.VVMA invalidation sequence with multiple VAs:
    1. Modify VS-stage PTEs of VA1, VA2, VA3
    2. SFENCE.W.INVAL
    3. HINVAL.VVMA to each VA
    4. SFENCE.INVAL.IR
    5. Store to VA1, VA2, VA3 succeeds
    """
    mems = [_vs_ro_mem(or_mask=mask) for mask in ("0x1000", "0x2000", "0x4000")]
    store_val = LoadImmediateStep(imm=0xDEAD)

    steps: list = [*mems, store_val, Comment(comment="Load each VA into the TLB, store faults (VS-stage W=0)")]
    for mem in mems:
        steps += [Load(memory=mem), AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[Store(memory=mem, value=store_val)])]

    steps.append(Comment(comment="1. Set W in each VS-stage leaf PTE"))
    originals = []
    for mem in mems:
        set_w, original = _set_w_steps(mem, g_stage=False)
        steps += set_w
        originals.append(original)

    vas = [LoadImmediateStep(imm=mem) for mem in mems]
    steps += vas
    steps.append(Comment(comment="2-4. SFENCE.W.INVAL, HINVAL.VVMA per VA, SFENCE.INVAL.IR from HS-mode"))
    steps.append(SupervisorCode(code=[Arithmetic(op="sfence.w.inval"), *[Arithmetic(op="hinval.vvma", src1=va, src2=0) for va in vas], Arithmetic(op="sfence.inval.ir")]))

    steps.append(Comment(comment="5. Stores now succeed"))
    for mem, original in zip(mems, originals):
        steps.append(Store(memory=mem, value=store_val))
        steps += _pte_changed_steps(mem, original, g_stage=False)

    return TestScenario.from_steps(
        id="19",
        name="SID_SVINVAL_19_hinval_vvma_multiple_vas",
        description="HINVAL.VVMA invalidation sequence with multiple VAs",
        env=_vs_env(),
        steps=steps,
    )


@svinval_scenario
def SID_SVINVAL_20_hinval_gvma_multiple_gpas():
    """
    HINVAL.GVMA invalidation sequence with multiple GPAs:
    1. Modify G-stage PTEs of GPA1, GPA2, GPA3
    2. SFENCE.W.INVAL
    3. HINVAL.GVMA to each GPA
    4. SFENCE.INVAL.IR
    5. Store to VA1, VA2, VA3 succeeds
    """
    mems = [_g_ro_mem(or_mask=mask) for mask in ("0x1000", "0x2000", "0x4000")]
    store_val = LoadImmediateStep(imm=0xDEAD)

    steps: list = [*mems, store_val, Comment(comment="Load each VA into the TLB, store faults (G-stage W=0)")]
    for mem in mems:
        steps += [Load(memory=mem), AssertException(cause=ExceptionCause.STORE_AMO_GUEST_PAGE_FAULT, code=[Store(memory=mem, value=store_val)])]

    steps.append(Comment(comment="1. Set W in each G-stage leaf PTE"))
    originals = []
    for mem in mems:
        set_w, original = _set_w_steps(mem, g_stage=True)
        steps += set_w
        originals.append(original)

    gpas = []
    for mem in mems:
        gpa = _gpa_shifted(mem)
        steps += gpa
        gpas.append(gpa[-1])
    steps.append(Comment(comment="2-4. SFENCE.W.INVAL, HINVAL.GVMA per GPA, SFENCE.INVAL.IR from HS-mode"))
    steps.append(SupervisorCode(code=[Arithmetic(op="sfence.w.inval"), *[Arithmetic(op="hinval.gvma", src1=gpa, src2=0) for gpa in gpas], Arithmetic(op="sfence.inval.ir")]))

    steps.append(Comment(comment="5. Stores now succeed"))
    for mem, original in zip(mems, originals):
        steps.append(Store(memory=mem, value=store_val))
        steps += _pte_changed_steps(mem, original, g_stage=True)

    return TestScenario.from_steps(
        id="20",
        name="SID_SVINVAL_20_hinval_gvma_multiple_gpas",
        description="HINVAL.GVMA invalidation sequence with multiple GPAs",
        env=_vs_env(),
        steps=steps,
    )


@svinval_scenario
def SID_SVINVAL_21_hinval_non_consecutive_invalidation():
    """
    HINVAL.VVMA / HINVAL.GVMA invalidation with non-consecutive instructions.
    Ensure SFENCE.W.INVAL, HINVAL.*, and SFENCE.INVAL.IR need not be consecutive.
    """
    vs_mem = _vs_ro_mem()
    g_mem = _g_ro_mem()
    store_val = LoadImmediateStep(imm=0xDEAD)
    vs_set_w, vs_original = _set_w_steps(vs_mem, g_stage=False)
    g_set_w, g_original = _set_w_steps(g_mem, g_stage=True)
    va = LoadImmediateStep(imm=vs_mem)
    gpa = _gpa_shifted(g_mem)

    return TestScenario.from_steps(
        id="21",
        name="SID_SVINVAL_21_hinval_non_consecutive_invalidation",
        description="HINVAL.VVMA/HINVAL.GVMA invalidation with non-consecutive instructions",
        env=_vs_env(),
        steps=[
            vs_mem,
            g_mem,
            store_val,
            Comment(comment="Load into the TLB, store faults (VS-stage / G-stage W=0)"),
            Load(memory=vs_mem),
            Load(memory=g_mem),
            AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[Store(memory=vs_mem, value=store_val)]),
            AssertException(cause=ExceptionCause.STORE_AMO_GUEST_PAGE_FAULT, code=[Store(memory=g_mem, value=store_val)]),
            Comment(comment="1. Set W in the VS-stage and G-stage leaf PTEs"),
            *vs_set_w,
            *g_set_w,
            va,
            *gpa,
            Comment(comment="2-4. SFENCE.W.INVAL, HINVAL.VVMA, HINVAL.GVMA, SFENCE.INVAL.IR with random ops in between"),
            SupervisorCode(
                code=[
                    Arithmetic(op="sfence.w.inval"),
                    Arithmetic(),
                    Arithmetic(op="hinval.vvma", src1=va, src2=0),
                    Arithmetic(),
                    Arithmetic(op="hinval.gvma", src1=gpa[-1], src2=0),
                    Arithmetic(),
                    Arithmetic(op="sfence.inval.ir"),
                ]
            ),
            Comment(comment="5. Stores now succeed"),
            Store(memory=vs_mem, value=store_val),
            Store(memory=g_mem, value=store_val),
            *_pte_changed_steps(vs_mem, vs_original, g_stage=False),
            *_pte_changed_steps(g_mem, g_original, g_stage=True),
        ],
    )


@svinval_scenario
def SID_SVINVAL_22_tvm_sfence_hinval_sfence_flow():
    """
    SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR in HS-mode with mstatus.TVM=1.
    HINVAL.GVMA faults ILLEGAL_INSTRUCTION; HINVAL.VVMA, SFENCE.W.INVAL, SFENCE.INVAL.IR do not.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE, modify=True)
    addr = LoadImmediateStep(imm=mem)

    return TestScenario.from_steps(
        id="22",
        name="SID_SVINVAL_22_tvm_sfence_hinval_sfence_flow",
        description="SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR flow in HS-mode with mstatus.TVM=1",
        env=_hs_env(),
        steps=[
            Comment(comment="Set mstatus.TVM=1"),
            CsrWrite(csr_name="mstatus", set_mask=TVM_BIT),
            mem,
            addr,
            Comment(comment="SFENCE.W.INVAL, HINVAL.VVMA unaffected by TVM"),
            Arithmetic(op="sfence.w.inval"),
            Arithmetic(op="hinval.vvma", src1=addr, src2=0),
            Comment(comment="HINVAL.GVMA faults with TVM=1"),
            AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[Arithmetic(op="hinval.gvma", src1=addr, src2=0)]),
            Comment(comment="SFENCE.INVAL.IR unaffected by TVM"),
            Arithmetic(op="sfence.inval.ir"),
        ],
    )


@svinval_scenario
def SID_SVINVAL_23_bare_metal_sfence_hinval_sfence_flow():
    """
    SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR in HS-mode with paging disabled.
    No exceptions expected.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE, modify=True)
    addr = LoadImmediateStep(imm=mem)
    one = LoadImmediateStep(imm=1)

    return TestScenario.from_steps(
        id="23",
        name="SID_SVINVAL_23_bare_metal_sfence_hinval_sfence_flow",
        description="SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR flow in Bare Metal HS-mode",
        env=TestEnvCfg(paging_modes=[PagingMode.DISABLED], priv_modes=[PrivilegeMode.S], virtualized=[False]),
        steps=[
            mem,
            addr,
            Arithmetic(op="sfence.w.inval"),
            Arithmetic(op="hinval.vvma", src1=addr, src2=0),
            Arithmetic(op="hinval.gvma", src1=addr, src2=0),
            Arithmetic(op="sfence.inval.ir"),
            one,
            AssertEqual(src1=one, src2=one),
        ],
    )


@svinval_scenario
def SID_SVINVAL_24_mmode_sfence_hinval_sfence_flow():
    """
    SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR in M-mode.
    No exceptions expected.
    """
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE, modify=True)
    addr = LoadImmediateStep(imm=mem)
    one = LoadImmediateStep(imm=1)

    return TestScenario.from_steps(
        id="24",
        name="SID_SVINVAL_24_mmode_sfence_hinval_sfence_flow",
        description="SFENCE.W.INVAL -> HINVAL.VVMA -> HINVAL.GVMA -> SFENCE.INVAL.IR flow in Machine mode",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.M]),
        steps=[
            mem,
            addr,
            Arithmetic(op="sfence.w.inval"),
            Arithmetic(op="hinval.vvma", src1=addr, src2=0),
            Arithmetic(op="hinval.gvma", src1=addr, src2=0),
            Arithmetic(op="sfence.inval.ir"),
            one,
            AssertEqual(src1=one, src2=one),
        ],
    )


def _hinval_operand_combos(op: str, id: str, id_name: str):
    """rs1/rs2 x0 vs non-x0 coverage for ``op``, each wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR."""
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE)
    addr = LoadImmediateStep(imm=mem)
    tag = LoadImmediateStep(imm=0x1)
    instrs = [
        Directive(directive=f"{op} x0, x0"),
        Arithmetic(op=op, src1=0, src2=tag),
        Arithmetic(op=op, src1=addr, src2=0),
        Arithmetic(op=op, src1=addr, src2=tag),
    ]
    steps: list = [mem, addr, tag, Comment(comment=f"{op}: x0/x0, x0/{id_name}, addr/x0, addr/{id_name}")]
    for instr in instrs:
        steps += [Arithmetic(op="sfence.w.inval"), instr, Arithmetic(op="sfence.inval.ir")]

    name = f"SID_SVINVAL_{id}_{op.replace('.', '_')}_opcode_rs1_rs2"
    return TestScenario.from_steps(
        id=id,
        name=name,
        description=f"{op.upper()} opcode coverage: rs1/rs2 each x0 and non-x0 ({id_name}), in HS-mode",
        env=_hs_env(),
        steps=steps,
    )


@svinval_scenario
def SID_SVINVAL_25_hinval_vvma_opcode_rs1_rs2():
    """
    HINVAL.VVMA opcode coverage: rs1 in {x0, VA} x rs2 in {x0, ASID}.
    Wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR sequence.
    """
    return _hinval_operand_combos("hinval.vvma", "25", "asid")


@svinval_scenario
def SID_SVINVAL_26_hinval_gvma_opcode_rs1_rs2():
    """
    HINVAL.GVMA opcode coverage: rs1 in {x0, GPA>>2} x rs2 in {x0, VMID}.
    Wrapped in SFENCE.W.INVAL / SFENCE.INVAL.IR sequence.
    """
    return _hinval_operand_combos("hinval.gvma", "26", "vmid")


@svinval_scenario
def SID_SVINVAL_27_sinval_vma_rs2_reserved_bits_ignored():
    """
    sinval.vma ignores rs2 bits above the implemented ASID bits, as sfence.vma does
    (norm:sfence-vma_rs2_bits).

    ``sinval.vma x0, rs2`` and ``sinval.vma va, rs2`` with rs2 = current ASID plus reserved bits set,
    between sfence.w.inval and sfence.inval.ir, must invalidate the current ASID (with V=1, the VS-level ASID).
    """

    def fence(rs1_va: bool):
        def steps(mem: Memory) -> list[TestStep]:
            rs2 = asid_with_reserved_bits()
            rs1 = [LoadImmediateStep(imm=mem)] if rs1_va else []
            return [
                *rs2,
                *rs1,
                Arithmetic(op="sfence.w.inval"),
                Arithmetic(op="sinval.vma", src1=rs1[0] if rs1 else 0, src2=rs2[-1]),
                Arithmetic(op="sfence.inval.ir"),
            ]

        return steps

    return TestScenario.from_steps(
        id="27",
        name="SID_SVINVAL_27_sinval_vma_rs2_reserved_bits_ignored",
        description="sinval.vma ignores rs2 bits above the implemented ASID bits",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.S], paging_modes=[PagingMode.SV39, PagingMode.SV48, PagingMode.SV57]),
        steps=[
            Comment(comment="sinval.vma x0, rs2 with reserved rs2 bits set"),
            *retargeted_page_steps(fence(rs1_va=False)),
            Comment(comment="sinval.vma va, rs2 with reserved rs2 bits set"),
            *retargeted_page_steps(fence(rs1_va=True)),
        ],
    )
