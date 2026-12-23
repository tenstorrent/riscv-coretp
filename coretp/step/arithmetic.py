# SPDX-FileCopyrightText: © 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0


from dataclasses import dataclass, field
from typing import Optional, Any, Union
from .step import TestStep
from coretp.rv_enums import AddressKind


@dataclass(frozen=True)
class Arithmetic(TestStep):
    """
    Represents an arithmetic operation in a test scenario.

    This test step defines arithmetic operations that modify the value of registers.

    ``src1`` and ``src2`` are optional, can be other steps or an immediate.
    """

    src1: Optional[Union[TestStep, int]] = None
    src2: Optional[Union[TestStep, int]] = None
    op: Optional[str] = None  # Instruction name, e.g., "add", "addi", "mul"
    arithmetic_type: Optional[str] = None


@dataclass(frozen=True)
class LoadImmediateStep(Arithmetic):
    """
    Load an immediate into a register (``li``).

    ``imm`` is an int, another step, or a str. A str is an assembler symbol or expression (e.g. an
    ``.equ`` the generator defines, or ``"sym/0xff*0x1f"``) that is passed through to ``li`` as is,
    so the assembler resolves it.
    """

    imm: Optional[Union[TestStep, int, str]] = None
    bits: Optional[int] = None  # max bits allowed for an immediate


@dataclass(frozen=True)
class LoadAddress(Arithmetic):
    """
    Load an address of a Memory or CodePage step into a register.

    ``kind`` picks the address: :attr:`AddressKind.VA` (the default), :attr:`AddressKind.PA`
    (the host-physical address in a virtualized test) or :attr:`AddressKind.GPA` (the VS-stage
    output a G-stage walk, ``hfence.gvma`` or ``htval`` sees). With VS-stage bare the GPA is the
    VA; with G-stage bare it is the PA.

    Example:
        mem = Memory(size=0x1000, ...)
        pa = LoadAddress(memory=mem, kind=AddressKind.PA)
        napot = Arithmetic("or", pa, LoadImmediateStep(imm=0x1FF))
        CsrWrite(csr_name="pmpaddr0", value=napot)

    :param memory: The Memory or CodePage step whose address should be loaded
    :type memory: Memory | CodePage
    :param kind: Which address to load
    :type kind: AddressKind
    """

    memory: Optional[Any] = None  # Will reference a Memory or CodePage step
    kind: AddressKind = AddressKind.VA
