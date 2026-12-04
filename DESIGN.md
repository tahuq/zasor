# zasor design notes

These design notes explain why zasor keeps its unit count report sorted, small and free of runtime dependencies.

Goal: unit count for locale identifiers. Non-goals: anything beyond that.

- Results sorted before printing.
- Works offline; nothing to install.
- Number formatting swaps comma and period between locales, so this case is handled explicitly.
