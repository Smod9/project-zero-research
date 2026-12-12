# Project Zero · Gravity

**What if we could harness gravity?** Join a global experiment in crowdsourced science.

Our first question is one we can test with public data. When two distant stars look like a pair, could the way we choose which pairs to study produce an apparent gravity signal?

Read the [project introduction](https://projectzero.sebgd.com/) or start with [Test 001](docs/test-001.md). The test is proposed. We have no result yet, and the experiment cannot establish that gravity can be controlled.

[Start here](docs/start-here.md) · [Discussions](https://github.com/Smod9/project-zero-research/discussions) · [Issues](https://github.com/Smod9/project-zero-research/issues)

## Where to start

- Check which of the published sample cuts can be reproduced from the [Gaia EDR3 wide-binary catalogue](https://zenodo.org/records/7629240). Flag missing fields or assumptions.
- Identify an alternative explanation, such as an unseen third star. Include the observable, a primary source and a way to distinguish competing explanations.
- Once there is a baseline, rerun it independently. A mismatch or null result is worth documenting.

See the [collaboration plan](docs/collaboration.md) for how contributions are reviewed. Use the issue templates to report a possible systematic error or a reproduction. Keep personal data, credentials and restricted material out of submissions.

## Research tools

The [learning plan](docs/learning-loop.md) describes how reviewed contributions might improve future research tools. The [offline eligibility check](learning/README.md) runs on synthetic examples. It does not train a model or test gravity.

Run its tests with Python 3.9 or later.

```sh
python3 -B -m unittest discover -s learning -p 'test_*.py'
```
