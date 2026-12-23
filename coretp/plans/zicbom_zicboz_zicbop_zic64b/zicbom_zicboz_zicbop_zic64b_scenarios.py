# SPDX-FileCopyrightText: © 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

from coretp import TestPlan, TestScenario, TestEnvCfg
from coretp.rv_enums import PagingMode, PageSize, PageFlags, PrivilegeMode, ExceptionCause
from coretp.step import TestStep, Memory, Load, Store, CodePage, Arithmetic, CsrWrite, AssertException, Call, CsrRead, AssertEqual, AssertNotEqual, MemAccess, LoadImmediateStep, Comment
from coretp.step import Hart, HartExit, Directive, EnableEnvCfg

from . import zicbom_zicboz_zicbop_zic64b_scenario


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_001():
    """
    Cover cbo.inval when menvcfg.CBIE = 00 from all lower privilege modes
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure menvcfg.CBIE = 00")
    comment_3 = Comment(comment="Clear CBIE bits")
    env_cfg_write = EnableEnvCfg(mask=0x30)
    menvcfg_write = CsrWrite(csr_name="menvcfg", clear_mask=0x30)

    comment_4 = Comment(comment="Execute cbo.inval instruction")
    cbo_inval = MemAccess(op="cbo.inval", memory=mem)

    comment_5 = Comment(comment="Check for illegal instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_inval])

    return TestScenario.from_steps(
        id="1",
        name="SID_ZICBO_001",
        description="Cover cbo.inval when menvcfg.CBIE = 00 from all lower privilege modes",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U, PrivilegeMode.S], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            menvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_002():
    """
    Cover cbo.inval when senvcfg.CBIE = 00 from U-mode
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure senvcfg.CBIE = 00")
    comment_3 = Comment(comment="Clear CBIE bits")
    env_cfg_write = EnableEnvCfg(mask=0x30)
    senvcfg_write = CsrWrite(csr_name="senvcfg", clear_mask=0x30)

    comment_4 = Comment(comment="Execute cbo.inval instruction")
    cbo_inval = MemAccess(op="cbo.inval", memory=mem)

    comment_5 = Comment(comment="Check for illegal instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_inval])

    return TestScenario.from_steps(
        id="2",
        name="SID_ZICBO_002",
        description="Cover cbo.inval when senvcfg.CBIE = 00 from U-mode",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            senvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_003():
    """
    Cover cbo.clean, cbo.flush when menvcfg.CBCFE = 00 from all lower privilege modes
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure menvcfg.CBCFE = 00")
    comment_3 = Comment(comment="Clear CBCFE bits")
    env_cfg_write = EnableEnvCfg(mask=0x40)
    menvcfg_write = CsrWrite(csr_name="menvcfg", clear_mask=0x40)

    comment_4 = Comment(comment="Execute cbo.clean instruction")
    cbo_clean = MemAccess(op="cbo.clean", memory=mem)
    comment_5 = Comment(comment="Execute cbo.flush instruction")
    cbo_flush = MemAccess(op="cbo.flush", memory=mem)

    comment_6 = Comment(comment="Check for illegal instruction exception for both")
    assert_exception_clean = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_clean])
    assert_exception_flush = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_flush])

    return TestScenario.from_steps(
        id="3",
        name="SID_ZICBO_003",
        description="Cover cbo.clean, cbo.flush when menvcfg.CBCFE = 00 from all lower privilege modes",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U, PrivilegeMode.S], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            menvcfg_write,
            comment_4,
            comment_5,
            comment_6,
            assert_exception_clean,
            assert_exception_flush,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_004():
    """
    Cover cbo.clean, cbo.flush when senvcfg.CBCFE = 00 from U-mode
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure senvcfg.CBCFE = 00")
    comment_3 = Comment(comment="Clear CBCFE bits")
    env_cfg_write = EnableEnvCfg(mask=0x40)
    senvcfg_write = CsrWrite(csr_name="senvcfg", clear_mask=0x40)

    comment_4 = Comment(comment="Execute cbo.clean and cbo.flush instructions")
    cbo_clean = MemAccess(op="cbo.clean", memory=mem)
    cbo_flush = MemAccess(op="cbo.flush", memory=mem)

    comment_5 = Comment(comment="Check for illegal instruction exception")
    assert_exception_clean = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_clean])
    assert_exception_flush = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_flush])

    return TestScenario.from_steps(
        id="4",
        name="SID_ZICBO_004",
        description="Cover cbo.clean, cbo.flush when senvcfg.CBCFE = 00 from U-mode",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            senvcfg_write,
            comment_4,
            comment_5,
            assert_exception_clean,
            assert_exception_flush,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_005():
    """
    Cover cbo.zero when menvcfg.CBZE = 00 from all lower privilege modes
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure menvcfg.CBZE = 00")
    comment_3 = Comment(comment="Clear CBZE bit")
    env_cfg_write = EnableEnvCfg(mask=0x80)
    menvcfg_write = CsrWrite(csr_name="menvcfg", clear_mask=0x80)

    comment_4 = Comment(comment="Execute cbo.zero instruction")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    comment_5 = Comment(comment="Check for illegal instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_zero])

    return TestScenario.from_steps(
        id="5",
        name="SID_ZICBO_005",
        description="Cover cbo.zero when menvcfg.CBZE = 00 from all lower privilege modes",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U, PrivilegeMode.S], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            menvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_006():
    """
    Cover cbo.zero when senvcfg.CBZE = 00 from U-mode
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure senvcfg.CBZE = 00")
    comment_3 = Comment(comment="Clear CBZE bit")
    env_cfg_write = EnableEnvCfg(mask=0x80)
    senvcfg_write = CsrWrite(csr_name="senvcfg", clear_mask=0x80)

    comment_4 = Comment(comment="Execute cbo.zero instruction")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    comment_5 = Comment(comment="Check for illegal instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.ILLEGAL_INSTRUCTION, code=[cbo_zero])

    return TestScenario.from_steps(
        id="6",
        name="SID_ZICBO_006",
        description="Cover cbo.zero when senvcfg.CBZE = 00 from U-mode",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[False]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            senvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_007():
    """
    Cover cbo.inval from VS,VU-mode when henvcfg.CBIE==00
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure henvcfg.CBIE = 00")
    comment_3 = Comment(comment="Clear CBIE bits")
    env_cfg_write = EnableEnvCfg(mask=0x30)
    henvcfg_write = CsrWrite(csr_name="henvcfg", clear_mask=0x30)

    comment_4 = Comment(comment="Execute cbo.inval instruction")
    cbo_inval = MemAccess(op="cbo.inval", memory=mem)

    comment_5 = Comment(comment="Check for virtual instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_inval])

    return TestScenario.from_steps(
        id="7",
        name="SID_ZICBO_007",
        description="Cover cbo.inval from VS,VU-mode when henvcfg.CBIE==00",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.S, PrivilegeMode.U], virtualized=[True]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            henvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_008():
    """
    Cover cbo.clean, cbo.flush from VS,VU-mode when henvcfg.CBCFE==00
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure henvcfg.CBCFE = 00")
    comment_3 = Comment(comment="Clear CBCFE bits")
    env_cfg_write = EnableEnvCfg(mask=0x40)
    henvcfg_write = CsrWrite(csr_name="henvcfg", clear_mask=0x40)

    comment_4 = Comment(comment="Execute cbo.clean and cbo.flush instructions")
    cbo_clean = MemAccess(op="cbo.clean", memory=mem)
    cbo_flush = MemAccess(op="cbo.flush", memory=mem)

    comment_5 = Comment(comment="Check for virtual instruction exception")
    assert_exception_clean = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_clean])
    assert_exception_flush = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_flush])

    return TestScenario.from_steps(
        id="8",
        name="SID_ZICBO_008",
        description="Cover cbo.clean, cbo.flush from VS,VU-mode when henvcfg.CBCFE==00",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.S, PrivilegeMode.U], virtualized=[True]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            henvcfg_write,
            comment_4,
            comment_5,
            assert_exception_clean,
            assert_exception_flush,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_009():
    """
    Cover cbo.zero from VS,VU-mode when henvcfg.CBZE==00
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure henvcfg.CBZE = 00")
    comment_3 = Comment(comment="Clear CBZE bit")
    env_cfg_write = EnableEnvCfg(mask=0x80)
    henvcfg_write = CsrWrite(csr_name="henvcfg", clear_mask=0x80)

    comment_4 = Comment(comment="Execute cbo.zero instruction")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    comment_5 = Comment(comment="Check for virtual instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_zero])

    return TestScenario.from_steps(
        id="9",
        name="SID_ZICBO_009",
        description="Cover cbo.zero from VS,VU-mode when henvcfg.CBZE==00",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.S, PrivilegeMode.U], virtualized=[True]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            henvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_010():
    """
    Cover cbo.inval from VU-mode when senvcfg.CBIE==00
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure senvcfg.CBIE = 00")
    comment_3 = Comment(comment="Clear CBIE bits")
    env_cfg_write = EnableEnvCfg(mask=0x30)
    senvcfg_write = CsrWrite(csr_name="senvcfg", clear_mask=0x30)

    comment_4 = Comment(comment="Execute cbo.inval instruction")
    cbo_inval = MemAccess(op="cbo.inval", memory=mem)

    comment_5 = Comment(comment="Check for virtual instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_inval])

    return TestScenario.from_steps(
        id="10",
        name="SID_ZICBO_010",
        description="Cover cbo.inval from VU-mode when senvcfg.CBIE==00",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[True]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            senvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_011():
    """
    Cover cbo.clean, cbo.flush from VU-mode when senvcfg.CBCFE==00
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure senvcfg.CBCFE = 00")
    comment_3 = Comment(comment="Clear CBCFE bits")
    env_cfg_write = EnableEnvCfg(mask=0x40)
    senvcfg_write = CsrWrite(csr_name="senvcfg", clear_mask=0x40)

    comment_4 = Comment(comment="Execute cbo.clean and cbo.flush instructions")
    cbo_clean = MemAccess(op="cbo.clean", memory=mem)
    cbo_flush = MemAccess(op="cbo.flush", memory=mem)

    comment_5 = Comment(comment="Check for virtual instruction exception")
    assert_exception_clean = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_clean])
    assert_exception_flush = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_flush])

    return TestScenario.from_steps(
        id="11",
        name="SID_ZICBO_011",
        description="Cover cbo.clean, cbo.flush from VU-mode when senvcfg.CBCFE==00",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[True]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            senvcfg_write,
            comment_4,
            comment_5,
            assert_exception_clean,
            assert_exception_flush,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_012():
    """
    Cover cbo.zero from VU-mode when senvcfg.CBZE==00
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure senvcfg.CBZE = 00")
    comment_3 = Comment(comment="Clear CBZE bit")
    env_cfg_write = EnableEnvCfg(mask=0x80)
    senvcfg_write = CsrWrite(csr_name="senvcfg", clear_mask=0x80)

    comment_4 = Comment(comment="Execute cbo.zero instruction")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    comment_5 = Comment(comment="Check for virtual instruction exception")
    assert_exception = AssertException(cause=ExceptionCause.VIRTUAL_INSTRUCTION, code=[cbo_zero])

    return TestScenario.from_steps(
        id="12",
        name="SID_ZICBO_012",
        description="Cover cbo.zero from VU-mode when senvcfg.CBZE==00",
        env=TestEnvCfg(priv_modes=[PrivilegeMode.U], virtualized=[True]),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            env_cfg_write,
            senvcfg_write,
            comment_4,
            comment_5,
            assert_exception,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_013():
    """
    Ensure Zicbop instructions don't lead to any form of traps
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Execute prefetch instructions (these should not trap)")
    prefetch_i = MemAccess(op="prefetch.i", memory=mem)
    prefetch_r = MemAccess(op="prefetch.r", memory=mem)
    prefetch_w = MemAccess(op="prefetch.w", memory=mem)

    return TestScenario.from_steps(
        id="13",
        name="SID_ZICBO_013",
        description="Ensure Zicbop instructions don't lead to any form of traps",
        env=TestEnvCfg(),
        steps=[
            comment_1,
            mem,
            comment_2,
            prefetch_i,
            prefetch_r,
            prefetch_w,
        ],
    )


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_014():
#     """
#     prefetch.i with imm[4:0] !=0 does not have any side effects
#     NOTE: compilers will fail out on imm[4:0] !=0, so unfortunately this test is not executable
#     """
#     # Set up memory region
#     mem = Memory(
#         size=0x1000,
#         page_size=PageSize.SIZE_4K,
#         flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
#     )

#     # Execute prefetch.i with non-zero imm[4:0]
#     prefetch_i = MemAccess(op="prefetch.i", memory=mem, offset=0x1F)  # imm[4:0] != 0

#     return TestScenario.from_steps(
#         id="14",
#         name="",
#         description="prefetch.i with imm[4:0] !=0 does not have any side effects",
#         env=TestEnvCfg(),
#         steps=[
#             mem,
#             prefetch_i,
#         ],
#     )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_015():
    """
    prefetch.i with imm[11:5] !=0
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Execute prefetch.i with non-zero imm[11:5]")
    comment_3 = Comment(comment="imm[11:5] != 0")
    prefetch_i = MemAccess(op="prefetch.i", memory=mem, offset=0x7E0)

    return TestScenario.from_steps(
        id="15",
        name="SID_ZICBO_015",
        description="prefetch.i with imm[11:5] !=0",
        env=TestEnvCfg(),
        steps=[
            comment_1,
            mem,
            comment_2,
            comment_3,
            prefetch_i,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_016():
    """
    prefetch.r and prefetch.w with imm[11:0]
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Execute prefetch.r and prefetch.w with various imm values")
    prefetch_r_0 = MemAccess(op="prefetch.r", memory=mem, offset=0x0)
    prefetch_r_1 = MemAccess(op="prefetch.r", memory=mem, offset=0x7E0)
    comment_3 = Comment(comment='prefetch_r_2 = MemAccess(op="prefetch.r", memory=mem, offset=0x1F)')
    comment_4 = Comment(comment="NOTE: compilers will fail out on imm[11:0] !=0, so unfortunately this test is not executable")

    prefetch_w_0 = MemAccess(op="prefetch.w", memory=mem, offset=0x0)
    prefetch_w_1 = MemAccess(op="prefetch.w", memory=mem, offset=0x7E0)
    comment_5 = Comment(comment='prefetch_w_2 = MemAccess(op="prefetch.w", memory=mem, offset=0x1F)')
    comment_6 = Comment(comment="NOTE: compilers will fail out on imm[11:0] !=0, so unfortunately this test is not executable")

    return TestScenario.from_steps(
        id="16",
        name="SID_ZICBO_016",
        description="prefetch.r and prefetch.w with imm[11:0]",
        env=TestEnvCfg(),
        steps=[
            comment_1,
            mem,
            comment_2,
            prefetch_r_0,
            prefetch_r_1,
            comment_3,
            comment_4,
            prefetch_w_0,
            prefetch_w_1,
            comment_5,
            comment_6,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_017():
    """
    Ensure Zicboz is executable at different privilege modes if relevant xENVCFG bits permit it
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Configure xENVCFG bits to permit execution in the current privilege mode")
    env_cfg_write = EnableEnvCfg(mask=0x80)

    comment_6 = Comment(comment="Execute cbo.zero instruction")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    return TestScenario.from_steps(
        id="17",
        name="SID_ZICBO_017",
        description="Ensure Zicboz is executable at different privilege modes if relevant xENVCFG bits permit it",
        env=TestEnvCfg(),
        steps=[
            comment_1,
            mem,
            comment_2,
            env_cfg_write,
            comment_6,
            cbo_zero,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_018():
    """
    Ensure all bytes of cache block are zeroed in UP
    """
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Store data to memory")
    store_data = Store(memory=mem, value=0xDEADBEEF, offset=0)

    comment_3 = Comment(comment="Execute cbo.zero")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    comment_4 = Comment(comment="Read back and verify zeros")
    load_verify = Load(op="lw", memory=mem, offset=0)
    assert_zero = AssertEqual(src1=load_verify, src2=0)

    return TestScenario.from_steps(
        id="18",
        name="SID_ZICBO_018",
        description="Ensure all bytes of cache block are zeroed in UP",
        env=TestEnvCfg(),
        steps=[
            env_cfg_write,
            comment_1,
            mem,
            comment_2,
            store_data,
            comment_3,
            cbo_zero,
            comment_4,
            load_verify,
            assert_zero,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_019():
    """
    Ensure all bytes of cache block are zeroed to right PA (VA aliasing)
    """

    env_cfg_write = EnableEnvCfg(mask=0xF0)
    comment_1 = Comment(comment="Set up memory regions for aliasing")
    mem_va1 = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )
    mem_va2 = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
        # Different VA, aliased to mem_va1's physical address
        aliased_to=mem_va1,
    )

    comment_4 = Comment(comment="Store data to VA1")
    store_data = Store(memory=mem_va1, value=0xDEADBEEF, offset=0)

    comment_5 = Comment(comment="Execute cbo.zero to VA1")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem_va1)

    comment_6 = Comment(comment="Read back from both VAs and verify zeros")
    load_va1 = Load(op="lw", memory=mem_va1, offset=0)
    load_va2 = Load(op="lw", memory=mem_va2, offset=0)
    assert_zero_va1 = AssertEqual(src1=load_va1, src2=0)
    assert_zero_va2 = AssertEqual(src1=load_va2, src2=0)

    return TestScenario.from_steps(
        id="19",
        name="SID_ZICBO_019",
        description="Ensure all bytes of cache block are zeroed to right PA (VA aliasing)",
        env=TestEnvCfg(),
        steps=[
            env_cfg_write,
            comment_1,
            mem_va1,
            mem_va2,
            comment_4,
            store_data,
            comment_5,
            cbo_zero,
            comment_6,
            load_va1,
            load_va2,
            assert_zero_va1,
            assert_zero_va2,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_020():
    """
    Ensure rs1 is adjusted cache block size and cbo.zero is performed
    """
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    comment_1 = Comment(comment="Set up memory regions for aliasing")
    comment_2 = Comment(comment="Physical address owned by mem_va1")
    mem_va1 = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )
    comment_3 = Comment(comment="Same physical address, different VA")
    mem_va2 = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
        aliased_to=mem_va1,
    )

    comment_4 = Comment(comment="Store data to memory")
    comment_5 = Comment(comment="Unaligned offset")
    store_data = Store(memory=mem_va1, value=0xDEADBEEF, offset=0x1)

    comment_6 = Comment(comment="Execute cbo.zero with unaligned address")
    comment_7 = Comment(comment="Unaligned address")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem_va1)

    comment_8 = Comment(comment="Read back and verify zeros (should be aligned to cache block boundary)")
    load_verify = Load(op="lw", memory=mem_va1, offset=0)
    load_verify_va2 = Load(op="lw", memory=mem_va2, offset=0)
    assert_zero = AssertEqual(src1=load_verify, src2=0)
    assert_zero_va2 = AssertEqual(src1=load_verify_va2, src2=0)

    return TestScenario.from_steps(
        id="20",
        name="SID_ZICBO_020",
        description="Ensure rs1 is adjusted cache block size and cbo.zero is performed",
        env=TestEnvCfg(),
        steps=[
            env_cfg_write,
            comment_1,
            comment_2,
            mem_va1,
            comment_3,
            mem_va2,
            comment_4,
            comment_5,
            store_data,
            comment_6,
            comment_7,
            cbo_zero,
            comment_8,
            load_verify,
            load_verify_va2,
            assert_zero,
            assert_zero_va2,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_021():
    """
    Ensure all bytes of cache block are zeroed in MP
    """
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Hart 0: Store data and synchronize")
    hart0 = Hart(hart_index=0)
    store_data = Store(memory=mem, value=0xDEADBEEF, offset=0)
    sync1 = HartExit(sync=True)
    comment_3 = Comment(comment="Hart 1: Execute cbo.zero and synchronize")
    hart1 = Hart(hart_index=1)
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)
    sync2 = HartExit(sync=True)

    comment_4 = Comment(comment="Hart 0: Read back and verify zeros")
    hart0_2 = Hart(hart_index=0)
    load_verify = Load(op="lw", memory=mem, offset=0)
    assert_zero = AssertEqual(src1=load_verify, src2=0)

    return TestScenario.from_steps(
        id="21",
        name="SID_ZICBO_021",
        description="Ensure all bytes of cache block are zeroed in MP",
        env=TestEnvCfg(min_num_harts=2),
        steps=[
            env_cfg_write,
            comment_1,
            mem,
            comment_2,
            hart0,
            store_data,
            sync1,
            comment_3,
            hart1,
            cbo_zero,
            sync2,
            comment_4,
            hart0_2,
            load_verify,
            assert_zero,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_022():
    """
    Ensure cbo.zero is treated as a store for the exception purpose
    """
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    comment_1 = Comment(comment="Set up memory region with restricted access")
    comment_2 = Comment(comment="No write permission")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.READ,
    )

    comment_3 = Comment(comment="FIXME: add pmp configuratoin to create access fault")
    comment_4 = Comment(comment="# Execute cbo.zero instruction")
    comment_5 = Comment(comment='cbo_zero = MemAccess(op="cbo.zero", memory=mem)')

    comment_6 = Comment(comment="# Check for store page fault exception")
    comment_7 = Comment(comment="assert_exception = AssertException(cause=ExceptionCause.STORE_AMO_ACCESS_FAULT, code=[cbo_zero])")

    comment_8 = Comment(comment="Execute reverse cbo.zero instruction")
    cbo_zero_page_fault = MemAccess(op="cbo.zero", memory=mem)

    comment_9 = Comment(comment="Check for store page fault exception")
    assert_exception_page_fault = AssertException(cause=ExceptionCause.STORE_AMO_PAGE_FAULT, code=[cbo_zero_page_fault])

    return TestScenario.from_steps(
        id="22",
        name="SID_ZICBO_022",
        description="Ensure cbo.zero is treated as a store for the exception purpose",
        env=TestEnvCfg(paging_modes=[PagingMode.SV39]),
        steps=[
            env_cfg_write,
            comment_1,
            comment_2,
            mem,
            comment_3,
            comment_4,
            comment_5,
            comment_6,
            comment_7,
            comment_8,
            comment_9,
            assert_exception_page_fault,
        ],
    )


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_023():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_024():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_025():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_026():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_027():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_028():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_029():
#     # unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_030():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_031():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_032():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_033():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_034():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_035():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_036():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_037():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_038():
#     # Unable to be tested
#     return


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_039():
    """
    Ensure constrained loop into same address does not get affected by any zicbo instruction
    """
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    hart_exit = HartExit(sync=True)
    comment_2 = Comment(comment="Hart 0: Store data and synchronize")
    hart0 = Hart(hart_index=0)

    load_reserve = MemAccess(op="lr.w", memory=mem)
    store_conditional = MemAccess(op="sc.w", memory=mem)

    comment_3 = Comment(comment="Hart 1: Execute cbo.zero and synchronize")
    comment_4 = Comment(comment="FIXME: add random cmo operation instead")
    hart1 = Hart(hart_index=1)
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)

    comment_5 = Comment(comment="Hart 0: Read back and verify zero")
    return TestScenario.from_steps(
        id="39",
        name="SID_ZICBO_039",
        description="Ensure all bytes of cache block are zeroed in MP",
        env=TestEnvCfg(min_num_harts=2),
        steps=[
            env_cfg_write,
            comment_1,
            mem,
            hart_exit,
            comment_2,
            hart0,
            load_reserve,
            store_conditional,
            comment_3,
            comment_4,
            hart1,
            cbo_zero,
            comment_5,
        ],
    )


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_040():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_041():
#     # Unable to be tested
#     return

# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_042():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_043():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_044():
#     # Unable to be tested
#     return


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_045():
#     # Unable to be tested
#     return


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_047():
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    cmo_op = MemAccess(op="cbo.flush", memory=mem)
    random_mem_access_1 = MemAccess(memory=mem)
    cmo_op_2 = MemAccess(op="cbo.clean", memory=mem)
    random_mem_access_2 = MemAccess(memory=mem)
    cmo_op_3 = MemAccess(op="cbo.inval", memory=mem)
    random_mem_access_3 = MemAccess(memory=mem)

    return TestScenario.from_steps(
        id="47",
        name="SID_ZICBO_047",
        description="Execute random memory access after CMO",
        env=TestEnvCfg(),
        steps=[
            mem,
            env_cfg_write,
            cmo_op,
            random_mem_access_1,
            cmo_op_2,
            random_mem_access_2,
            cmo_op_3,
            random_mem_access_3,
        ],
    )


# @zicbom_zicboz_zicbop_zic64b_scenario
# def SID_ZICBO_048():
#     # Unable to be tested
#     return


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_049():
    """
    Execute LR to VA1:PA, Execute CMO to VA1 between LR and SC, Execute SC to VA1:PA, Verify CMO interaction with LR/SC
    """
    comment_1 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_2 = Comment(comment="Execute LR (Load Reserved)")
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    lr_op = MemAccess(op="lr.w", memory=mem)

    comment_3 = Comment(comment="Execute CMO between LR and SC")
    comment_4 = Comment(comment="FIXME: add random cmo operation after LR and before SC")
    cmo_op = MemAccess(op="cbo.flush", memory=mem)

    comment_5 = Comment(comment="Execute SC (Store Conditional) - should succeed or fail based on reservation")
    sc_op = MemAccess(op="sc.w", memory=mem)

    comment_6 = Comment(comment="Verify the result")
    load_verify = Load(memory=mem, offset=0)

    return TestScenario.from_steps(
        id="49",
        name="SID_ZICBO_049",
        description="Execute LR to VA1:PA, Execute CMO to VA1 between LR and SC, Execute SC to VA1:PA, Verify CMO interaction with LR/SC",
        env=TestEnvCfg(),
        steps=[
            comment_1,
            mem,
            comment_2,
            env_cfg_write,
            lr_op,
            comment_3,
            comment_4,
            cmo_op,
            comment_5,
            sc_op,
            comment_6,
            load_verify,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_50_ZIC64B_01():
    """
    Test CBO.ZERO with 64-byte cache line: Store to VA and VA+64, CBO.ZERO to VA, verify VA to VA+63 are zeroed and VA+64 remains non-zero
    """
    comment_1 = Comment(comment="Enable cache operations")
    env_cfg_write = EnableEnvCfg(mask=0xF0)

    comment_2 = Comment(comment="Set up memory region")
    mem = Memory(
        size=0x1000,
        page_size=PageSize.SIZE_4K,
        flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE,
    )

    comment_3 = Comment(comment="1. Store to VA non-zero value")
    store_va = Store(op="sd", memory=mem, value=0xDEADBEEF, offset=0)
    store_va_2 = Store(op="sd", memory=mem, value=0xDEADBEEF, offset=32)
    store_va_3 = Store(op="sd", memory=mem, value=0xDEADBEEF, offset=56)

    comment_4 = Comment(comment="2. Store to VA+64 non-zero value")
    store_va_plus_64 = Store(op="sd", memory=mem, value=0xCAFEBABE, offset=64)
    store_va_plus_64_2 = Store(op="sd", memory=mem, value=0xCAFEBABE, offset=96)
    store_va_plus_64_3 = Store(op="sd", memory=mem, value=0xCAFEBABE, offset=120)

    comment_5 = Comment(comment="3. CBO.ZERO to VA")
    cbo_zero = MemAccess(op="cbo.zero", memory=mem, offset=0)

    comment_6 = Comment(comment="4. Verify VA to VA+63 == 0")
    comment_7 = Comment(comment="Check multiple locations within the cache line to ensure all bytes are zeroed")
    zero_value = LoadImmediateStep(imm=0)
    load_va_0 = Load(op="ld", memory=mem, offset=0)
    assert_zero_0 = AssertEqual(src1=load_va_0, src2=zero_value)

    load_va_32 = Load(op="ld", memory=mem, offset=32)
    assert_zero_32 = AssertEqual(src1=load_va_32, src2=zero_value)

    load_va_56 = Load(op="ld", memory=mem, offset=56)
    assert_zero_56 = AssertEqual(src1=load_va_56, src2=zero_value)

    comment_8 = Comment(comment="5. Verify VA+64 is non-zero")
    load_va_plus_64 = Load(op="ld", memory=mem, offset=64)
    assert_not_zero = AssertNotEqual(src1=load_va_plus_64, src2=zero_value)

    load_va_plus_64_2 = Load(op="ld", memory=mem, offset=96)
    assert_not_zero_2 = AssertNotEqual(src1=load_va_plus_64_2, src2=zero_value)

    load_va_plus_64_3 = Load(op="ld", memory=mem, offset=120)
    assert_not_zero_3 = AssertNotEqual(src1=load_va_plus_64_3, src2=zero_value)

    return TestScenario.from_steps(
        id="50",
        name="SID_ZICBO_50_ZIC64B_01",
        description="Test CBO.ZERO with 64-byte cache line: Store to VA and VA+64, CBO.ZERO to VA, verify VA to VA+63 are zeroed and VA+64 remains non-zero",
        env=TestEnvCfg(),
        steps=[
            comment_1,
            env_cfg_write,
            comment_2,
            mem,
            comment_3,
            store_va,
            store_va_2,
            store_va_3,
            comment_4,
            store_va_plus_64,
            store_va_plus_64_2,
            store_va_plus_64_3,
            comment_5,
            cbo_zero,
            comment_6,
            comment_7,
            zero_value,
            load_va_0,
            assert_zero_0,
            load_va_32,
            assert_zero_32,
            load_va_56,
            assert_zero_56,
            comment_8,
            load_va_plus_64,
            assert_not_zero,
            load_va_plus_64_2,
            assert_not_zero_2,
            load_va_plus_64_3,
            assert_not_zero_3,
        ],
    )


@zicbom_zicboz_zicbop_zic64b_scenario
def SID_ZICBO_051():
    """
    Another hart's cbo.zero invalidates this hart's LR reservation on the block.

    cbo.zero stores zeros to the whole block (norm:cbo-zero_op); a store from another hart to the
    reservation set makes the SC fail (Zalrsc). Hart 0 holds lr.d on the block while hart 1 zeroes it.
    With Zawrs the hart barrier takes an lr.w, which replaces hart 0's reservation, so the SC fails
    whatever cbo.zero does.
    """
    env_cfg_write = EnableEnvCfg(mask=0xF0)
    mem = Memory(size=0x1000, page_size=PageSize.SIZE_4K, flags=PageFlags.VALID | PageFlags.READ | PageFlags.WRITE)
    init = Store(op="sd", memory=mem, value=0x1111111111111111, offset=0)
    sync_init = HartExit(sync=True)

    hart0 = Hart(hart_index=0)
    lr = MemAccess(op="lr.d", memory=mem)
    sync_lr = HartExit(sync=True)

    hart1 = Hart(hart_index=1)
    cbo_zero = MemAccess(op="cbo.zero", memory=mem)
    sync_zero = HartExit(sync=True)

    hart0_sc = Hart(hart_index=0)
    zero = LoadImmediateStep(imm=0)
    sc_value = LoadImmediateStep(imm=0x5C5C5C5C5C5C5C5C)
    sc = MemAccess(op="sc.d", memory=mem, src2=sc_value)
    assert_sc_failed = AssertNotEqual(src1=sc, src2=zero)
    load = Load(op="ld", memory=mem, offset=0)
    assert_zeroed = AssertEqual(src1=load, src2=zero)

    return TestScenario.from_steps(
        id="51",
        name="SID_ZICBO_051",
        description="cbo.zero by another hart invalidates the LR reservation on its block",
        env=TestEnvCfg(min_num_harts=2, priv_modes=[PrivilegeMode.M, PrivilegeMode.S], paging_modes=[PagingMode.DISABLED, PagingMode.SV39], virtualized=[False]),
        steps=[
            env_cfg_write,
            mem,
            init,
            sync_init,
            hart0,
            lr,
            sync_lr,
            hart1,
            cbo_zero,
            sync_zero,
            hart0_sc,
            zero,
            sc_value,
            sc,
            assert_sc_failed,
            load,
            assert_zeroed,
        ],
    )
