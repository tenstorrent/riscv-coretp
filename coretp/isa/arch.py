# SPDX-FileCopyrightText: © 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

from typing import Iterable

from coretp.rv_enums import BaseArch, Extension, Xlen

"""
This Module to provide an enumerated list of valid ISA extensions supported by GCC.

This file contains a list of march string names for GCC, taken from: https://gcc.gnu.org/onlinedocs/gcc/RISC-V-Options.html
"""


class RvArch:
    """
    Representation of RISC-V architecture in Python
    """

    def __init__(self, base_arch: BaseArch, extensions: Extension):
        self.base_arch = base_arch
        self.extensions = extensions
        self.xlen = self.base_arch_to_xlen(base_arch)

    def __eq__(self, other: "RvArch") -> bool:
        """
        Check if two RvArch objects are equal (matching base_arch and extensions)
        """
        return self.base_arch == other.base_arch and self.extensions == other.extensions

    def __str__(self) -> str:
        ext = [e.name.lower() for e in Extension if self.extensions & e and e.name is not None]
        single_letter_extensions = ""
        multi_letter_extensions = []
        for e in ext:
            if len(e) == 1:
                single_letter_extensions += e
            else:
                multi_letter_extensions.append(e)

        isa_str = f"{self.base_arch}{single_letter_extensions}"
        if multi_letter_extensions:
            isa_str += "_" + "_".join(multi_letter_extensions)
        return isa_str

    @staticmethod
    def base_arch_to_xlen(base_arch: BaseArch) -> Xlen:
        if base_arch == BaseArch.RV32E or base_arch == BaseArch.RV32I:
            return Xlen.XLEN32
        elif base_arch == BaseArch.RV64I:
            return Xlen.XLEN64
        else:
            raise ValueError(f"Invalid base architecture: {base_arch}")

    @classmethod
    def from_extensions(cls, xlen: Xlen, extensions: Iterable[str]) -> "RvArch":
        """
        Build an RvArch from XLEN and a list of enabled extension names. Names coretp doesn't model are skipped.
        """
        base_arch = BaseArch.RV32I if xlen == Xlen.XLEN32 else BaseArch.RV64I
        mask = Extension.I
        for name in extensions:
            if name.upper() in Extension.__members__:
                mask |= Extension[name.upper()]
        return cls(base_arch=base_arch, extensions=mask)
