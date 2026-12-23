# SPDX-FileCopyrightText: © 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Optional, Any, Union, Mapping

from .step import TestStep
from coretp.rv_enums import (
    PageSize,
    PageFlags,
    Pbmt,
    PmaAmoType,
    PmaCacheability,
    PmaCombining,
    PmaMemoryType,
    PmaRouting,
    PmaRsrv,
    PteFrame,
    PteLevel,
)


@dataclass(frozen=True)
class PmpSpec:
    """
    PMP permissions of the region the solver places memory in. PMP binds S/U accesses (and their
    implicit page-table walks) only.

    :param read: PMP R
    :param write: PMP W; requires ``read`` (R=0/W=1 is reserved)
    :param execute: PMP X
    """

    read: bool = True
    write: bool = True
    execute: bool = True

    def __post_init__(self):
        if self.write and not self.read:
            raise ValueError("PmpSpec: write without read (R=0,W=1 is reserved)")


@dataclass(frozen=True)
class PmaSpec:
    """
    PMA attributes of the region the solver places memory in. ``None`` leaves an attribute to the
    solver's default.

    :param memory_type: memory type
    :param cacheability: cacheability
    :param combining: combining
    :param amo_type: AMO class supported
    :param rsrv: LR/SC reservability
    :param routing_to: coherent or noncoherent routing
    :param read: PMA R
    :param write: PMA W
    :param execute: PMA X
    """

    memory_type: Optional[PmaMemoryType] = None
    cacheability: Optional[PmaCacheability] = None
    combining: Optional[PmaCombining] = None
    amo_type: Optional[PmaAmoType] = None
    rsrv: Optional[PmaRsrv] = None
    routing_to: Optional[PmaRouting] = None
    read: Optional[bool] = None
    write: Optional[bool] = None
    execute: Optional[bool] = None

    def __post_init__(self):
        for name, value, kind in (
            ("memory_type", self.memory_type, PmaMemoryType),
            ("cacheability", self.cacheability, PmaCacheability),
            ("combining", self.combining, PmaCombining),
            ("amo_type", self.amo_type, PmaAmoType),
            ("rsrv", self.rsrv, PmaRsrv),
            ("routing_to", self.routing_to, PmaRouting),
        ):
            if value is not None and not isinstance(value, kind):
                raise TypeError(f"PmaSpec.{name} must be a {kind.__name__}, got {value!r}")
        if not self.attrs():
            raise ValueError("PmaSpec needs at least one attribute")

    def attrs(self) -> dict[str, Union[str, bool]]:
        """The requested attributes by field name, as RiescueD ``pma_*`` values."""
        return {name: value.value if isinstance(value, Enum) else value for name, value in asdict(self).items() if value is not None}


@dataclass(frozen=True)
class Memory(TestStep):
    """
    Represents a memory allocation in a test scenario.

    This test step defines memory regions for test scenarios, including
    page sizes, paging modes, and memory protection configurations.

    :param size: Size of memory region in bytes; if None, defaults to total memory needed (page_size * num_pages)
    :type size: Optional[int]
    :param page_size: Size of memory pages (e.g., "SIZE_4K", "SIZE_2M", "SIZE_1G"),
        or a tuple of PageSize values to allow randomization across multiple sizes
    :type page_size: Union[PageSize, tuple[PageSize, ...]]
    :param flags: Memory protection flags
    :type flags: PageFlags
    :param page_cross_en: Whether page crossing is enabled
    :type page_cross_en: bool
    :param alignment: Memory alignment requirements. Applies to the VA, the guest-physical
        address (GPA) and the host-physical address (HPA) alike.
    :type alignment: Optional[int]
    :param num_pages: Number of pages; the pages are contiguous in VA, GPA and HPA.
    :type num_pages: Optional[int]
    :param base_pa: Host-physical address (HPA) - used to request a specific PPN. Accepts
        either a literal ``int`` or a :class:`RetrieveAddress` step whose
        resolved value (from FeatMgr/cpu_config.json) is used at lowering time.
    :type base_pa: Optional[Union[int, TestStep]]
    :param base_va: Virtual address - used to request a specific VPN
    :type base_va: Optional[int]
    :param aliased_to: References another :class:`Memory` step. When set, this region is
        allocated its own distinct virtual address but is mapped to the **same physical
        address** as the referenced step (VA->PA aliasing). Mutually exclusive with
        ``base_pa`` and limited to single-page regions.
    :type aliased_to: Optional[Memory]
    :param alias_same_guest_phys: Only valid with ``aliased_to``. When True, the alias also shares the
        referenced step's guest-physical address. By default each alias gets its own GPA and
        the G-stage maps both GPAs to the shared HPA.
    :type alias_same_guest_phys: bool
    :param modify: Whether memory can be modified
    :type modify: bool
    :param modify_leaf: Whether G-stage leaf pagetable can be modified
    :type modify_leaf: bool
    :param modify_nonleaf: Whether G-stage non-leaf pagetable can be modified
    :type modify_nonleaf: bool
    :param needs_io: Whether memory needs IO support
    :type needs_io: bool
    :param secure: Whether memory should be allocated from the secure region (sets PA bit 55).
        Requires a CPU config with secure region defined in mmap.
    :type secure: bool
    :param pmp: Place the memory (all pages) inside a PMP region with these permissions.
    :type pmp: Optional[PmpSpec]
    :param pma: Place the memory (all pages) inside a PMA region with these attributes.
    :type pma: Optional[PmaSpec]
    :param pbmt: Svpbmt type of the leaf PTE; a tuple gives one value per page (length ``num_pages``).
    :type pbmt: Optional[Union[Pbmt, tuple[Pbmt, ...]]]
    :param pte_pmp: Place page-table frames of the mapping in PMP regions, by :class:`PteFrame`. A frame
        the drawn walk does not have is skipped.
    :type pte_pmp: Mapping[PteFrame, PmpSpec]
    :param pte_pma: Place page-table frames in PMA regions, by frame as ``pte_pmp``.
    :type pte_pma: Mapping[PteFrame, PmaSpec]

    .. code-block:: python

        # The table holding the VS leaf PTE sits in a read-only PMP region, so a VS A/D update to it
        # is denied by PMP once it passes G-stage translation.
        Memory(flags=VRWAD, exclude_flags=PageFlags.ACCESSED, pte_pmp={PteFrame.LEAF: PmpSpec(write=False, execute=False)})
    """

    size: Optional[int] = None
    page_size: Union[PageSize, tuple[PageSize, ...]] = PageSize.SIZE_4K
    flags: PageFlags = PageFlags.VALID | PageFlags.READ | PageFlags.WRITE | PageFlags.EXECUTE
    exclude_flags: Optional[PageFlags] = None
    page_cross_en: bool = False
    alignment: Optional[int] = None
    base_pa: Optional[Union[int, TestStep]] = None
    base_va: Optional[int] = None
    aliased_to: Optional["Memory"] = None
    alias_same_guest_phys: bool = False
    num_pages: Optional[int] = 1
    or_mask: Optional[str] = None
    modify: bool = False
    modify_leaf: bool = False
    modify_nonleaf: bool = False
    needs_io: bool = False
    secure: bool = False

    # Solver placement of the data, its leaf type and its page-table frames
    pmp: Optional[PmpSpec] = None
    pma: Optional[PmaSpec] = None
    pbmt: Optional[Union[Pbmt, tuple[Pbmt, ...]]] = None
    pte_pmp: Mapping[PteFrame, PmpSpec] = field(default_factory=dict)
    pte_pma: Mapping[PteFrame, PmaSpec] = field(default_factory=dict)

    # VS-stage non-leaf attributes
    nonleaf_flags: Optional[PageFlags] = None
    nonleaf_exclude_flags: Optional[PageFlags] = None

    # G-stage attributes: VS-leaf × G-leaf
    leaf_gleaf_flags: Optional[PageFlags] = None
    leaf_gleaf_exclude_flags: Optional[PageFlags] = None
    vleaf_page_size: Optional[Union[PageSize, tuple[PageSize, ...]]] = None

    # G-stage attributes: VS-nonleaf × G-leaf
    nonleaf_gleaf_flags: Optional[PageFlags] = None
    nonleaf_gleaf_exclude_flags: Optional[PageFlags] = None
    vnonleaf_page_size: Optional[Union[PageSize, tuple[PageSize, ...]]] = None

    # G-stage attributes: VS-leaf × G-nonleaf
    leaf_gnonleaf_flags: Optional[PageFlags] = None
    leaf_gnonleaf_exclude_flags: Optional[PageFlags] = None

    # G-stage attributes: VS-nonleaf × G-nonleaf
    nonleaf_gnonleaf_flags: Optional[PageFlags] = None
    nonleaf_gnonleaf_exclude_flags: Optional[PageFlags] = None

    def __post_init__(self):
        # Validate VA->PA aliasing requests as early as possible (at scenario-definition time).
        if self.aliased_to is not None:
            if not isinstance(self.aliased_to, Memory):
                raise TypeError(f"Memory.aliased_to must reference another Memory step, got {type(self.aliased_to).__name__}")
            if self.base_pa is not None:
                raise ValueError("Memory cannot set both aliased_to and base_pa: an alias takes its PA from the referenced step, not a literal/keyed PA.")
            if self.num_pages not in (None, 1):
                raise ValueError(f"Memory.aliased_to only supports single-page regions, got num_pages={self.num_pages}.")
        elif self.alias_same_guest_phys:
            raise ValueError("Memory.alias_same_guest_phys requires aliased_to.")
        self._check_placement()

    def _check_placement(self):
        for name, spec, kind in (("pmp", self.pmp, PmpSpec), ("pma", self.pma, PmaSpec)):
            if spec is None:
                continue
            if not isinstance(spec, kind):
                raise TypeError(f"Memory.{name} must be a {kind.__name__}, got {type(spec).__name__}")
            if self.aliased_to is not None:
                raise ValueError(f"Memory cannot set both aliased_to and {name}: an alias takes its PA from the referenced step.")
            if self.base_pa is not None:
                raise ValueError(f"Memory cannot set both base_pa and {name}: a fixed PA is not placed in a region.")
        if isinstance(self.pbmt, tuple):
            if len(self.pbmt) != (self.num_pages or 1):
                raise ValueError(f"Memory.pbmt tuple needs one value per page ({self.num_pages or 1}), got {len(self.pbmt)}.")
            pbmts = self.pbmt
        else:
            pbmts = () if self.pbmt is None else (self.pbmt,)
        for pbmt in pbmts:
            if not isinstance(pbmt, Pbmt):
                raise TypeError(f"Memory.pbmt must be a Pbmt, got {pbmt!r}")
        for name, frames, kind in (("pte_pmp", self.pte_pmp, PmpSpec), ("pte_pma", self.pte_pma, PmaSpec)):
            for frame, spec in frames.items():
                if not isinstance(frame, PteFrame):
                    raise TypeError(f"Memory.{name} keys must be PteFrame, got {frame!r}")
                if not isinstance(spec, kind):
                    raise TypeError(f"Memory.{name}[{frame!r}] must be a {kind.__name__}, got {type(spec).__name__}")


@dataclass(frozen=True)
class CodePage(Memory):
    """
    Represents a code page in a test scenario. Defines memory region code exists in, not instructions in page.
    Does not branch to ``CodePage``. Use ``Call`` to jump to ``CodePage``.

    :param code: List of instructions to be added to the code page.

    .. code-block:: python

        CodePage(size=0x1000, code=[
            Arithmetic(op=ArithmeticOp.ADD, a=1, b=2),
        ])

    """

    code: list[TestStep] = field(default_factory=list)

    def __post_init__(self):
        super().__post_init__()
        if any(isinstance(step, CodePage) for step in self.code):
            raise ValueError("CodePage cannot contain another CodePage")


@dataclass(frozen=True)
class ModifyPte(TestStep):
    """
    Represents a modify PTE instruction in a test scenario.

    :param memory: Memory to modify PTE
    :param level: int level of PTE to modify
    :param make_recursive: bool whether to make the PTE recursive

    """

    memory: Optional[Memory] = None
    level: Optional[int] = None
    make_recursive: bool = False


@dataclass(frozen=True)
class PteRef:
    """
    The VS-stage PTE that translates ``memory`` at walk ``level``. Used as the expected
    ``htval`` of a guest-page fault raised by the implicit VS-stage page-table walk, which is
    the PTE's guest-physical address >> 2.

    ``memory`` must set ``modify=True`` so the PTE addresses are published.

    :param memory: Memory whose translation walks the PTE
    :param level: page-table level (0 = 4KiB leaf level, increasing toward the root)
    """

    memory: Memory
    level: int

    def __post_init__(self):
        if not isinstance(self.memory, Memory):
            raise TypeError(f"PteRef.memory must be a Memory step, got {type(self.memory).__name__}")
        if not self.memory.modify:
            raise ValueError("PteRef.memory must set modify=True so its page-table entries are published.")
        if isinstance(self.level, bool) or not isinstance(self.level, int) or self.level < 0:
            raise ValueError(f"PteRef.level must be a non-negative int, got {self.level!r}")


@dataclass(frozen=True)
class ReadPTE(TestStep):
    """
    Represents a read PTE instruction in a test scenario.

    :param memory: Memory to read PTE from
    :param level: level of PTE to read (int or PteLevel.NONLEAF/PteLevel.LEAF/PteLevel.FINAL)
    :param g_level: g-stage level of PTE to read (int or PteLevel.NONLEAF/PteLevel.LEAF); only valid with level=PteLevel.FINAL
    :param napot_offset: for an Svnapot (64KB) page, which of the 16 contiguous 4K sub-page PTEs to
        read (0..15). Reads the PTE for VA = memory + napot_offset*0x1000. None for non-NAPOT pages.

    """

    memory: Optional[Memory] = None
    level: Optional[Union[int, PteLevel]] = None
    g_level: Optional[Union[int, PteLevel]] = None
    napot_offset: Optional[int] = None


@dataclass(frozen=True)
class WritePTE(TestStep):
    """
    Represents a write PTE instruction in a test scenario. t2 contains pte entry to write

    :param memory: Memory to write PTE to
    :param level: level of PTE to write (int or PteLevel.NONLEAF/PteLevel.LEAF/PteLevel.FINAL)
    :param g_level: g-stage level of PTE to write (int or PteLevel.NONLEAF/PteLevel.LEAF); only valid with level=PteLevel.FINAL
    :param napot_offset: for an Svnapot (64KB) page, which of the 16 contiguous 4K sub-page PTEs to
        write (0..15). Writes the PTE for VA = memory + napot_offset*0x1000. None for non-NAPOT pages.

    """

    memory: Optional[Memory] = None
    level: Optional[Union[int, PteLevel]] = None
    g_level: Optional[Union[int, PteLevel]] = None
    src: Optional[Union[TestStep, int]] = None
    napot_offset: Optional[int] = None


@dataclass(frozen=True)
class RequestPmaRegion(Memory):
    """
    Request a PMA (Physical Memory Attributes) configuration for a given memory region

    This test step allows test scenarios to specify desired PMA attributes for a memory region.
    The framework/simulator is responsible for configuring the PMA to match these attributes.

    Note: This is a placeholder for future PMA attribute support.

    :param pma_attributes: Reserved for future PMA attributes support
    :type pma_attributes: Optional[Any]
    """

    pma_attributes: Optional[Any] = None
