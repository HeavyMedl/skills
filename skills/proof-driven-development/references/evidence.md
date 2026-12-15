# Evidence

What supports this method, how strongly, and where support is missing.
Checked 2026-12-15. "Abstract" means the full paper was not read.

## Requirements and traceability

| Source | Says | Limits |
| --- | --- | --- |
| [Mäder and Egyed, 2015](https://doi.org/10.1007/s10664-014-9314-z) | In a controlled experiment with 71 people, those with traceability were on average 24% faster and 50% more correct | Abstract. People sketched solutions on paper. No agents |
| [Rempel and Mäder, 2017](https://doi.org/10.1109/TSE.2016.2622264) | Across 24 open-source projects, more complete traceability went with a lower defect rate in three of the four activities studied | Abstract. A regression on existing projects, so other causes are possible |
| [NASA Software Engineering Handbook, SWE-052](https://swehb.nasa.gov/display/SWEHBVD/SWE-052+-+Bidirectional+Traceability) | Trace both ways, to find untested requirements, extra tests and extra functionality | Written for NASA's classes of software |
| [ISTQB Foundation syllabus 4.0.1, section 1.4.4](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf) | Traceability supports coverage evaluation, impact analysis and audits | Professional consensus, not an experiment |
| [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) | Defines nine qualities of a well-formed requirement | Paid standard, not read. Taken from [ImReq](https://arxiv.org/abs/2611.36969), which summarizes it |
| [EARS](https://alistairmavin.com/ears/) | Five sentence patterns, plus combinations, for clear requirements | The author's own guide |
| [OpenFastTrace](https://github.com/itsallcode/openfasttrace) | Open-source tracing that reports orphaned and outdated links, with a revision per item | A tool's design, not a study. Consider it when a chain needs design documents too |
| Source tags in [Doxygen](https://www.doxygen.nl/manual/commands.html), [StrictDoc](https://github.com/strictdoc-project/strictdoc/blob/main/docs/strictdoc_01_user_guide.sdoc) and [OpenFastTrace](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide/reference/input_format_support.md) | Each links code to a requirement with its own syntax | No shared standard was found. `@behavior` is this skill's convention |

## Tests

| Source | Says | Limits |
| --- | --- | --- |
| [Petrović et al., 2021](https://arxiv.org/abs/2103.07189) | With almost 15 million mutants at Google, developers using mutation testing wrote more and better tests, and mutants were coupled with real faults | Abstract. One company, with mutants shown in code review |

Characterization testing comes from Michael Feathers, *Working Effectively with
Legacy Code* (2004). The book was not reread for this page.

## Benchmarks

| Source | Says | Limits |
| --- | --- | --- |
| [Laaber et al., 2019](https://research.chalmers.se/en/publication/?id=511491) | Microbenchmark results on public clouds varied from 0.03% to over 100% relative standard deviation, by benchmark and environment | Read in summary only |
| [Grambow et al., 2022](https://arxiv.org/abs/2212.09515) | Microbenchmarks can flag application slowdowns if false alarms are acceptable, but miss some, since they leave out integration | Read in summary only |
| [benchstat](https://pkg.go.dev/golang.org/x/perf/cmd/benchstat) | Take at least 10 runs, fix the number first, and do not rerun until a change appears | One tool's guide |
| [Criterion.rs](https://bheisler.github.io/criterion.rs/book/faq.html) | Do not rely on timing from hosted CI. Count instructions there | One tool's guide |

No established practice named "benchmark-driven development" was found. The
common term is continuous benchmarking.

## Agents

| Source | Says | Limits |
| --- | --- | --- |
| [He et al., Cursor study](https://arxiv.org/abs/2511.04427) | Adoption brought a large but temporary rise in velocity, and a lasting rise in static analysis warnings and complexity | Abstract. One tool, open-source projects |
| [Liu et al.](https://arxiv.org/abs/2603.28592) | Of the issues found in 302.6k AI-authored commits, 22.7% of those tracked were still in the latest version | Abstract. Issues are what static analysis can see |
| [ImpossibleBench](https://arxiv.org/abs/2510.20270) | Agents can pass tests by breaking the specification, including by changing tests | Abstract. The tasks are built to conflict |
| [Gloaguen et al.](https://arxiv.org/abs/2602.11988) | Context files did not generally improve success and raised cost by over 20%. Agents followed their instructions, but repository overviews did not help | Abstract |
| [Lulla et al.](https://arxiv.org/abs/2601.20404) | `AGENTS.md` went with 28.64% lower median runtime and 16.58% fewer output tokens | Abstract. 124 pull requests |

The last two differ on cost. Both fit the advice here: keep guidance short,
include only what the code cannot show, and enforce the rest with checks.

## Architecture

| Source | Says | Limits |
| --- | --- | --- |
| [Cockburn, Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture) | Put ports and adapters between the application and the outside, so it can run and be tested alone | The author's own pattern |
| [Spring Modulith](https://docs.spring.io/spring-modulith/reference/fundamentals.html) | A module has an exposed API, hidden internals and declared dependencies, and the structure can be verified | One framework's definition |
| [Kladov, ARCHITECTURE.md](https://matklad.github.io/2021/02/06/ARCHITECTURE.md.html) | Newcomers spend far longer finding where to change code than writing the change, so keep a short map | One maintainer's estimate, not a study |

## Not established

- No source above tests this whole method, with or without agents.
- No source shows that a behavior catalog improves agent results. The case is
  an inference from the human studies and from how agents fail.
- The example limits come from one project. They are not recommended values.
- Size limits are a practical proxy. A smaller program is not always better.
