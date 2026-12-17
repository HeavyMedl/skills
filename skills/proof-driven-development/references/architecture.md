# Architecture

A behavior says what the system does. The architecture says where that belongs.
Agents build in slices, and each slice can work while the structure erodes. So
record the structure, give every behavior one home in it, and check the rules.

Use the architecture the project chose. Do not replace it with one you prefer.

## Record it

Keep the choice and its reasons in a decision record. Keep the current map in
one short file, such as `ARCHITECTURE.md`, linked from `AGENTS.md`:

```markdown
Style: modular monolith. Why: docs/decisions/0003-architecture.md

| Module | Owns | Files | Public interface | May use |
| --- | --- | --- | --- | --- |
| orders | Carts, orders | `src/orders/` | `src/orders/api` | catalog, payments |
| catalog | Products, prices | `src/catalog/` | `src/catalog/api` | none |
```

If the project has no recorded choice, describe the structure it has. Then ask
the owner to confirm it. Do not invent one.

## Connect behaviors to it

- Give each entry a `Module` from the map. The trace script can check it.
- A behavior has one owner. If it needs several modules, the module that
  starts or coordinates the work owns it. Name more than one only when
  the code that decides it is truly split.
- Keep structure out of the behavior's text. The text says the result, and the
  field says the home. Moving code then changes the field, not the meaning.
- Keep the ID when a behavior moves. An area prefix is a label, not a path.

Behaviors that will not settle in one module often show a wrong boundary.
Raise that with the owner.

## Choose or change a project layout

Start with a task a maintainer needs to do. Where would they change a rule,
rebuild an asset or diagnose a failed package? Use the module map and the
closest working example. Check the stack's maintained guidance for required
paths, discovery rules and defaults. Cite the relevant guidance and name
which choices are local. A directory name alone cannot enforce a boundary.

- Group related files by owner. Keep product-specific tools with the product.
  Move code into a shared module when consumers need the same contract.
- Separate editable inputs, files needed at runtime and disposable outputs.
  Record how to rebuild shipped files. Keep required metadata and stable IDs
  with their files. Check what gets published or loaded automatically.
- Keep existing entry points working. For each move, list the old path, new
  home, reason and affected callers. Skip moves that add nesting without
  making a task clearer. Keep behavior changes separate.

### Prove a move

1. Inventory the actual working tree, including local edits, untracked inputs,
   hidden metadata and ignored outputs. Record which files, tests and packages
   the tools discover. Preserve local work and plan a reversible move.
2. Update the map, callers, generators, discovery patterns, boundary checks,
   hooks, automation and documentation together. Search for stale references.
   Check that old build products stay ignored on an existing checkout.
3. Compare the inventories by identity. Explain additions and removals. A
   passing suite can hide a missing test directory. Exercise the moved boundary
   with a forbidden dependency and confirm the check rejects it.
4. Verify the exact proposed files in a clean directory without previous build
   outputs. Run the supported entry points and inspect the resulting package
   when applicable. Also test the existing workspace for stale paths. Report
   any unverified paths and follow [cleanup guidance](operations.md).

## Place a new slice

1. Name the behavior, then the module that owns its data or rule.
2. Find the nearest existing slice in that module. Follow its shape.
3. List what it needs from other modules. Use their public interfaces only.
4. Put each part where the style below says it goes.
5. Check that every new dependency is allowed by the map.
6. If any step fails, stop. Offer the owner two options: fit the change to the
   structure, or change the structure with a decision record, the map and the
   check. Make a structure change before the feature, as its own commit.

| Style | Where a slice goes | Rule to check |
| --- | --- | --- |
| Modular monolith | Inside one module, from its interface to its data | No import of another module's internals, no access to its data, no cycles |
| Hexagonal (ports and adapters) | Rule in the core, a port it defines, an adapter outside | The core imports no adapter, framework or driver |
| Layered | One part per layer it needs | Dependencies point one way, and skip no layer unless allowed |
| Vertical slice | One folder per feature | Features do not import each other |
| Framework structure | Where the framework's conventions put it | Runtimes stay apart, such as server and client |

Styles combine. A modular monolith can use ports and adapters inside one
module. Record which style applies at which level.

## Check it

Turn the "May use" column into a check that blocks. Use the language's own
means first, such as packages, visibility or Go's `internal` folders. Otherwise
use an import checker:

| Language | Tools to consider |
| --- | --- |
| Java, Kotlin | [ArchUnit](https://www.archunit.org/userguide/html/000_Index.html), [Spring Modulith](https://docs.spring.io/spring-modulith/reference/) |
| JavaScript, TypeScript | [dependency-cruiser](https://github.com/sverweij/dependency-cruiser), [eslint-plugin-boundaries](https://github.com/javierbrea/eslint-plugin-boundaries) |
| Python | [Import Linter](https://import-linter.readthedocs.io/en/stable/) |
| PHP | [Deptrac](https://deptrac.github.io/deptrac/) |
| Go | [`internal` packages](https://go.dev/doc/modules/layout) |

Prove it: add one forbidden import, and watch the check fail. An import check
does not see shared tables, events or copied rules. Look for those in review.

Before extending a component, use the [review questions and tests](fitness.md)
for dependencies, cancellation and overlapping work.
