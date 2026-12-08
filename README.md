# Named entity recognition in football tweets

“Robert Lewandowski” and “FC Barcelona” both look like names. In a match report, one is a player and the other is a club. This project fine-tunes spaCy on a custom annotated corpus to make that distinction in English-language football tweets.

![Annotated example marking Robert Lewandowski as a player and FC Barcelona as a club](docs/annotated-tweet.gif)

[View the annotated tweet without animation](docs/annotated-tweet.png)

## The corpus

The [JSON annotations](project-1-at-2023-04-30-18-27-525c20fc.json) contain **199 source posts** and eight entity types. The [CoNLL export](project-1-at-2023-04-30-09-04-525c20fc.conll) represents boundaries with BIO tags. The chart counts original annotated spans, so a multi-word name can count once here and cover several tokens during training.

![Original annotation counts by type, led by clubs with 266 spans and players with 246](docs/entity-counts.png)

## What the model predicts

The [training notebook](NER_Sporttweets.ipynb) aligns the annotations, adds an example without entities, makes a 75/25 split and trains the NER component from `en_core_web_sm`. This implementation keeps the boundary prefixes in its spaCy labels. In the saved run, **Thomas Tuchel** is returned as `Thomas / B-TrName` and `Tuchel / I-TrName` (coach).

The [inference notebook](spacy_FT_Model_.ipynb) also shows a useful failure case: the model labels *Alexis Mac* as a player but tags *Allister* as part of a coach’s name. The training output includes token-alignment warnings, so some annotated spans are ignored during training. See the [German project report](NER_Seminararbeit_Koukash.pdf) for the full write-up.

## Run the notebooks

```sh
python -m pip install jupyter spacy scikit-learn pandas matplotlib
python -m spacy download en_core_web_sm
jupyter notebook NER_Sporttweets.ipynb
```

Replace the two original Downloads paths in the data-loading cell with the JSON and CoNLL files in this repository. Run the training notebook from the project directory to write `NER_Modell/`. Then open the inference notebook from the same directory to tag a new sentence and visualize predictions with displaCy. The trained checkpoint is not included.
