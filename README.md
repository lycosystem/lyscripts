# Repository Coverage

[Full report](https://htmlpreview.github.io/?https://github.com/lycosystem/lyscripts/blob/python-coverage-comment-action-data/htmlcov/index.html)

| Name                                       |    Stmts |     Miss |   Cover |   Missing |
|------------------------------------------- | -------: | -------: | ------: | --------: |
| src/lyscripts/\_\_init\_\_.py              |       31 |        7 |     77% |60-61, 69-75 |
| src/lyscripts/\_\_main\_\_.py              |        3 |        3 |      0% |       3-6 |
| src/lyscripts/\_version.py                 |       11 |        0 |    100% |           |
| src/lyscripts/cli.py                       |       45 |       26 |     42% |65-71, 85-91, 104-120 |
| src/lyscripts/compute/\_\_init\_\_.py      |        5 |        1 |     80% |        22 |
| src/lyscripts/compute/\_\_main\_\_.py      |        5 |        5 |      0% |       3-8 |
| src/lyscripts/compute/evidence.py          |       65 |       41 |     37% |45, 60-61, 72-95, 124-192, 196-197 |
| src/lyscripts/compute/posteriors.py        |       46 |       19 |     59% |102-142, 146-147 |
| src/lyscripts/compute/prevalences.py       |       98 |        5 |     95% |63-65, 276-277 |
| src/lyscripts/compute/priors.py            |       35 |        2 |     94% |   110-111 |
| src/lyscripts/compute/risks.py             |       51 |       33 |     35% |47-65, 81-135, 139-140 |
| src/lyscripts/compute/utils.py             |      118 |        6 |     95% |95, 146, 177, 188, 240, 250 |
| src/lyscripts/configs.py                   |      287 |       39 |     86% |97, 129, 172, 180, 224, 278, 284-285, 296, 482-484, 492, 501-502, 537-546, 557, 675, 715-730, 773 |
| src/lyscripts/data/\_\_init\_\_.py         |        6 |        1 |     83% |        53 |
| src/lyscripts/data/\_\_main\_\_.py         |       18 |       18 |      0% |      3-36 |
| src/lyscripts/data/collect/\_\_init\_\_.py |       58 |       27 |     53% |56-58, 64, 76, 92-116, 137-144 |
| src/lyscripts/data/enhance.py              |       19 |        6 |     68% |40-48, 52-53 |
| src/lyscripts/data/fetch.py                |       21 |        7 |     67% |42-52, 56-57 |
| src/lyscripts/data/filter.py               |       48 |       30 |     38% |43-66, 76-94, 98-99 |
| src/lyscripts/data/generate.py             |       35 |        4 |     89% |58, 63, 95-96 |
| src/lyscripts/data/join.py                 |       22 |       10 |     55% |61-77, 81-82 |
| src/lyscripts/data/lyproxify.py            |      123 |       67 |     46% |31-34, 39-46, 90-119, 132-142, 173, 250-282, 293-307, 340-341 |
| src/lyscripts/data/split.py                |       29 |       14 |     52% |33-65, 72-73 |
| src/lyscripts/data/utils.py                |        9 |        0 |    100% |           |
| src/lyscripts/decorators.py                |       41 |        4 |     90% | 53-55, 70 |
| src/lyscripts/evaluate.py                  |       70 |       52 |     26% |29-35, 43-70, 87, 102-103, 114-134, 139-197, 201-205 |
| src/lyscripts/integrate.py                 |       46 |       22 |     52% |46-53, 104-154, 162-163 |
| src/lyscripts/plots.py                     |      160 |       18 |     89% |46-47, 56, 185-186, 336, 341, 370-392, 399 |
| src/lyscripts/sample.py                    |      137 |       12 |     91% |35-36, 74, 132-135, 175, 191, 304, 425-426 |
| src/lyscripts/schedule.py                  |       11 |        5 |     55% |24-28, 32-33 |
| src/lyscripts/schema.py                    |       22 |        3 |     86% | 61-62, 66 |
| src/lyscripts/utils.py                     |       84 |        5 |     94% |25, 141-142, 196-197 |
| **TOTAL**                                  | **1759** |  **492** | **72%** |           |


## Setup coverage badge

Below are examples of the badges you can use in your main branch `README` file.

### Direct image

[![Coverage badge](https://raw.githubusercontent.com/lycosystem/lyscripts/python-coverage-comment-action-data/badge.svg)](https://htmlpreview.github.io/?https://github.com/lycosystem/lyscripts/blob/python-coverage-comment-action-data/htmlcov/index.html)

This is the one to use if your repository is private or if you don't want to customize anything.

### [Shields.io](https://shields.io) Json Endpoint

[![Coverage badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/lycosystem/lyscripts/python-coverage-comment-action-data/endpoint.json)](https://htmlpreview.github.io/?https://github.com/lycosystem/lyscripts/blob/python-coverage-comment-action-data/htmlcov/index.html)

Using this one will allow you to [customize](https://shields.io/endpoint) the look of your badge.
It won't work with private repositories. It won't be refreshed more than once per five minutes.

### [Shields.io](https://shields.io) Dynamic Badge

[![Coverage badge](https://img.shields.io/badge/dynamic/json?color=brightgreen&label=coverage&query=%24.message&url=https%3A%2F%2Fraw.githubusercontent.com%2Flycosystem%2Flyscripts%2Fpython-coverage-comment-action-data%2Fendpoint.json)](https://htmlpreview.github.io/?https://github.com/lycosystem/lyscripts/blob/python-coverage-comment-action-data/htmlcov/index.html)

This one will always be the same color. It won't work for private repos. I'm not even sure why we included it.

## What is that?

This branch is part of the
[python-coverage-comment-action](https://github.com/marketplace/actions/python-coverage-comment)
GitHub Action. All the files in this branch are automatically generated and may be
overwritten at any moment.