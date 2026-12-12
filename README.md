# Project Zero · Gravity

**What if we could harness gravity?** Join a global experiment in crowdsourced science.

## Why now?

**What if the next clue comes from your garage?** In 1937, radio engineer Grote Reber built a telescope in his backyard. With it, he made the [first radio map of the sky](https://www.gb.nrao.edu/GBTopsdocs/primer/reber_s_prototype_radio_tel.htm).

A mechanic, a statistician and a physicist can look at the same strange reading and think of three different ways to test it. Today, you can sit at your kitchen table, open a [public catalogue of stars](https://zenodo.org/records/7629240) and ask AI to explain the math or help write code to test a hunch.

We want people around the world to [contribute their ideas, AI tokens and spare computing time](docs/collaboration.md). With permission, we’d use reviewed contributions, including failed tests, to [train a model specifically for gravity research](docs/learning-loop.md). Could a model that learns how one person caught a hidden assumption spot it in a different study? Could it suggest a test none of us thought to run?

## Our first test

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
