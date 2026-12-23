# SPDX-FileCopyrightText: © 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

from enum import Enum, IntEnum, IntFlag, auto


class PageSize(Enum):
    SIZE_4K = 0x1000
    SIZE_2M = 0x200000
    SIZE_1G = 0x40000000
    SIZE_512G = 0x8000000000
    SIZE_256T = 0x1000000000000
    CUSTOM = auto()


class PagingMode(Enum):
    DISABLED = auto()
    SV32 = auto()
    SV39 = auto()
    SV48 = auto()
    SV57 = auto()
    BARE = auto()

    @classmethod
    def from_string(cls, name: str) -> "PagingMode":
        return cls[name.upper()]

    def __str__(self) -> str:
        return self.name.lower()


class AddressKind(Enum):
    """Which address of a memory: virtual (VA), physical (PA, the HPA when virtualized) or guest-physical (GPA)."""

    VA = auto()
    PA = auto()
    GPA = auto()


class PteLevel(Enum):
    NONLEAF = "nonleaf"  # level immediately before leaf
    LEAF = "leaf"
    FINAL = "final"


class Pbmt(IntEnum):
    """Svpbmt memory type of a leaf PTE (PTE[62:61])."""

    PMA = 0
    NC = 1
    IO = 2


class PteFrame(Enum):
    """
    A page-table frame of a mapping, for ``Memory.pte_pmp`` / ``Memory.pte_pma``.

    ``LEAF`` is the VS / single-stage table holding the leaf PTE and ``NONLEAF`` the tables above it.
    ``LEAF_GLEAF`` / ``LEAF_GNONLEAF`` are the G-stage walk of the page's GPA (the table holding its
    G-stage leaf PTE / the others); ``NONLEAF_GLEAF`` / ``NONLEAF_GNONLEAF`` the same for the G-stage
    walks of the VS tables. ``LEVEL<N>`` is the table holding the level-N PTEs, ``GLEVEL<G>`` level G
    of the G-stage walk of the page's GPA and ``LEVEL<N>_GLEVEL<G>`` level G of the G-stage walk of
    the level-N VS table.
    """

    LEAF = "leaf"
    NONLEAF = "nonleaf"
    LEAF_GLEAF = "leaf_gleaf"
    LEAF_GNONLEAF = "leaf_gnonleaf"
    NONLEAF_GLEAF = "nonleaf_gleaf"
    NONLEAF_GNONLEAF = "nonleaf_gnonleaf"
    LEVEL0 = "level0"
    LEVEL1 = "level1"
    LEVEL2 = "level2"
    LEVEL3 = "level3"
    LEVEL4 = "level4"
    GLEVEL0 = "glevel0"
    GLEVEL1 = "glevel1"
    GLEVEL2 = "glevel2"
    GLEVEL3 = "glevel3"
    GLEVEL4 = "glevel4"
    LEVEL0_GLEVEL0 = "level0_glevel0"
    LEVEL0_GLEVEL1 = "level0_glevel1"
    LEVEL0_GLEVEL2 = "level0_glevel2"
    LEVEL0_GLEVEL3 = "level0_glevel3"
    LEVEL0_GLEVEL4 = "level0_glevel4"
    LEVEL1_GLEVEL0 = "level1_glevel0"
    LEVEL1_GLEVEL1 = "level1_glevel1"
    LEVEL1_GLEVEL2 = "level1_glevel2"
    LEVEL1_GLEVEL3 = "level1_glevel3"
    LEVEL1_GLEVEL4 = "level1_glevel4"
    LEVEL2_GLEVEL0 = "level2_glevel0"
    LEVEL2_GLEVEL1 = "level2_glevel1"
    LEVEL2_GLEVEL2 = "level2_glevel2"
    LEVEL2_GLEVEL3 = "level2_glevel3"
    LEVEL2_GLEVEL4 = "level2_glevel4"
    LEVEL3_GLEVEL0 = "level3_glevel0"
    LEVEL3_GLEVEL1 = "level3_glevel1"
    LEVEL3_GLEVEL2 = "level3_glevel2"
    LEVEL3_GLEVEL3 = "level3_glevel3"
    LEVEL3_GLEVEL4 = "level3_glevel4"
    LEVEL4_GLEVEL0 = "level4_glevel0"
    LEVEL4_GLEVEL1 = "level4_glevel1"
    LEVEL4_GLEVEL2 = "level4_glevel2"
    LEVEL4_GLEVEL3 = "level4_glevel3"
    LEVEL4_GLEVEL4 = "level4_glevel4"


class PageFlags(IntFlag):
    VALID = 0b0000_0001
    READ = 0b0000_0010
    WRITE = 0b0000_0100
    EXECUTE = 0b0000_1000
    USER = 0b0001_0000
    GLOBAL = 0b0010_0000
    ACCESSED = 0b0100_0000
    DIRTY = 0b1000_0000

    @classmethod
    def from_string(cls, name: str) -> "PageFlags":
        return cls[name.upper()]
