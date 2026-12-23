# SPDX-FileCopyrightText: © 2026 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

"""
Enumerated PMA attributes. Values are RiescueD's ``pma_*`` directive values.
"""

from enum import Enum


class PmaMemoryType(Enum):
    MEMORY = "memory"
    IO = "io"
    CH0 = "ch0"
    CH1 = "ch1"


class PmaCacheability(Enum):
    CACHEABLE = "cacheable"
    NONCACHEABLE = "noncacheable"


class PmaCombining(Enum):
    COMBINING = "combining"
    NONCOMBINING = "noncombining"


class PmaAmoType(Enum):
    NONE = "none"
    SWAP = "swap"
    LOGICAL = "logical"
    ARITHMETIC = "arithmetic"
    AMOCASQ = "amocasq"


class PmaRsrv(Enum):
    NONE = "none"
    NON_EVENTUAL = "non_eventual"
    EVENTUAL = "eventual"


class PmaRouting(Enum):
    COHERENT = "coherent"
    NONCOHERENT = "noncoherent"
