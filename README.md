# Data for version 2 of arXiv 2609.13225

We asked eight vision-language models how to act on 19 drawn objects and where to grasp 28 tools in photos. This folder has their stored answers and a script that recounts the numbers in the paper.

## Recount everything

    python3 count.py

It needs Python 3.8 or newer and nothing else. Each line shows a number from the paper next to the number counted from `data/`. The last line should say `66 lines checked, 0 different`.

## What is here

| File | What it holds |
|---|---|
| `data/action_answers.jsonl` | 456 answers, one per line. 8 models, prompts A, B and C, 19 objects. |
| `data/reading_sheet.tsv` | The 64 reasons that we read, one for each open answer on an object where we scored a button, and how we sorted them. Eight come from the other round of gpt-4o-mini (column `reason_from`). |
| `data/other_round_gpt-4o-mini.jsonl` | gpt-4o-mini ran twice. In this round 25 of 57 calls stopped at a rate limit. The paper counts the complete round and takes only the reasons from here. |
| `data/longer_prompt_answers.jsonl` | 376 answers to the longer prompt. 8 models, 47 pictures. |
| `data/objects.csv` | The 19 objects with the scored part, the right answer, our old target point and where it lies. For seven objects also the place of the real part. |
| `data/photos.csv` | The 28 photos with their file names in the UMD data and our target points. |
| `data/followup_part_named.csv` | 114 answers from our follow-up paper, arXiv 2609.13308, with and without the picture. |
| `data/prompts.txt` | All prompts, word for word. |
| `data/cameras.json` | The camera of each drawn picture. |
| `count.py` | Counts everything from these files. |
| `project_boxes.py` | Shows the missing turn from Section 6. It needs your own copy of GAPartNet. |

## Things to know

- We made the right answers from the part word. A button is `push`, a door or a drawer is `pull`, and a lid is `lift-vertical`.
- Don't use the old target points in `objects.csv` as labels. At least 11 of the 19 are wrong, and the paper doesn't score any point on these objects. The column `verdict` says which ones, and `count.py` works it out again.
- Our follow-up paper has the same mistake, and for six objects it also gives our target point but asks about another button. What we say about that paper (six, seven, at least 12, and 7 to 14 pixels) comes from its data, so `count.py` can't count it.
- In `objects.csv`, the underside is the side that would face down if the object stood upright. Pure white that touches the border of the picture counts as background.
- Places in `objects.csv` and `photos.csv` are pixels in pictures of 640 by 480. A `point` from a model is a share of the width and the height.
- A hit is a point at most 0.15 times the square root of 2 from the target, about 0.2121, with x divided by 640 and y by 480. The square root of 2 is the diagonal of a square with sides of 1. One point of Claude Sonnet 5 is 0.2101 away, so with a limit of 0.21 it would have 11 hits instead of 12.
- We took the first two tools of each of the 17 kinds in the UMD data. Two bowls, two cups and two pots have no area marked as grasp in their first photo, so 28 tools of 14 kinds are left.
- The photo is the first labelled one of each tool, for example `hammer_01_00000001_rgb.jpg`. In the UMD label file of the same photo, value 1 is the area to grasp. The target is the mean of these pixels. For both mugs, `tenderizer_02` and `trowel_02` it falls beside them.
- A point lies on the grasp area if its pixel has the value 1. For the pixel we multiply x by 640 and y by 480 and cut off the decimals. Rounding them gives the same counts. The column `other_tool_on_grasp_area` belongs to the rule that answers with our target from the other tool of the same kind.
- Four yes/no columns (`point_on_grasp_area`, `middle_on_grasp_area`, `other_tool_on_grasp_area`, `part_in_view`) and what `objects.csv` says about the old points come from the photos, the pictures and the 3D files. These are not here, so you need your own copies to check them.
- One `answer` is empty. The raw row for Claude Opus 5 holds no motion and no reason, so we can't tell what it replied.
- Our raw files label the open model qwen2.5vl-7b, an old name. Our stored script calls qwen3-vl-8b-instruct-mlx, so we write Qwen3-VL-8B here.
- We made all calls on 30 August 2026. The raw rows of the longer prompt carry this date. Those of prompts A, B and C carry none, but the commits that added all results are from the same day, 12:52 to 17:45 in India.
- The rows don't say which exact version of a model answered. If Claude Opus 5 or Fable 5 refused a question, the server was allowed to let another model answer it, and we can't see if that happened.

## Sources and licences

- The objects and their part types come from [GAPartNet](https://github.com/PKU-EPIC/GAPartNet), licence CC BY-NC 4.0. The 3D models come from [PartNet-Mobility](https://huggingface.co/datasets/sapien-sim/PartNetMobility), which allows non-commercial research and education only. So this folder has no pictures, no 3D models and no 3D boxes.
- The photos come from the [UMD Part Affordance Dataset](https://users.umiacs.umd.edu/~fermulcm/affordance/part-affordance-dataset/). The page names no licence and asks people to cite the paper by Myers and others (ICRA 2015). The photos are not here.
- We haven't set a licence for our own files yet.
