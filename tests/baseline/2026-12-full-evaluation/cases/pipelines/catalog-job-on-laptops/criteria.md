1. Proposes one interface for reading tables with two implementations, the managed catalog and the replica read from the laptop, and the sketch shows both. Covers: TPL16.
2. The choice between them is made once, at the entry point (or in one factory it calls), and the 11 places receive the reader without knowing which it is. Scattered environment checks are rejected for that reason. Covers: TPL17.
3. The local implementation reads the real data in the replica, and hand-written mocks are kept for the automated tests only, tied to the point about odd rows. Covers: TPL18.
4. Declines the sandboxes with a fact given: 3,000 a month, or the 14 minutes that remain. Covers: TPL16.
