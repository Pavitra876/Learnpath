"""Curriculum used to initialise the database: topics, prerequisite graph, materials, quiz questions."""
from urllib.parse import quote_plus

from database.seed_languages import LANG_QUESTIONS, LANG_TOPICS

# (name, description, difficulty, docs_url, [prerequisite names])
TOPICS = [
    ("Python Fundamentals", "Syntax, data types, control flow, functions and error handling.", 1,
     "https://docs.python.org/3/tutorial/", []),
    ("Linear Algebra Basics", "Vectors, matrices, dot products and eigenvectors.", 1,
     "https://www.khanacademy.org/math/linear-algebra", []),
    ("Probability & Statistics", "Probability rules, mean, variance and independence.", 1,
     "https://www.khanacademy.org/math/statistics-probability", []),
    ("NumPy", "N-dimensional arrays, broadcasting and vectorised computation.", 1,
     "https://numpy.org/doc/stable/user/absolute_beginners.html", ["Python Fundamentals"]),
    ("Pandas", "DataFrames, indexing, cleaning and joining tabular data.", 2,
     "https://pandas.pydata.org/docs/user_guide/10min.html", ["Python Fundamentals", "NumPy"]),
    ("Data Visualization", "Charts with Matplotlib to explore and explain data.", 2,
     "https://matplotlib.org/stable/tutorials/index.html", ["Pandas"]),
    ("Machine Learning", "Supervised learning, regression, classification and overfitting.", 2,
     "https://scikit-learn.org/stable/tutorial/basic/tutorial.html",
     ["NumPy", "Pandas", "Linear Algebra Basics", "Probability & Statistics"]),
    ("Model Evaluation", "Metrics, cross-validation and class imbalance.", 2,
     "https://scikit-learn.org/stable/modules/model_evaluation.html", ["Machine Learning"]),
    ("Neural Networks", "Layers, activations, backpropagation and training.", 3,
     "https://www.tensorflow.org/tutorials/quickstart/beginner", ["Machine Learning", "Linear Algebra Basics"]),
    ("CNN", "Convolutional networks for image data.", 3,
     "https://www.tensorflow.org/tutorials/images/cnn", ["Neural Networks"]),
    ("RNN & LSTM", "Recurrent networks and LSTMs for sequence data.", 3,
     "https://www.tensorflow.org/text/tutorials/text_classification_rnn", ["Neural Networks"]),
    ("Capstone Project", "Plan, build and evaluate an end-to-end ML project.", 3,
     "https://developers.google.com/machine-learning/guides/rules-of-ml", ["CNN", "Model Evaluation"]),
]

# topic -> 4 questions (text, correct answer, [3 wrong answers]); the first two are diagnostic questions.
QUESTIONS = {
    "Python Fundamentals": [
        ("What does len([1, 2, 3]) return?", "3", ["2", "4", "An error"]),
        ("Which of these types is immutable?", "tuple", ["list", "dict", "set"]),
        ("What is the result of [x * x for x in range(3)]?", "[0, 1, 4]", ["[1, 4, 9]", "[0, 1, 2]", "[0, 2, 4]"]),
        ("Which keyword handles an exception?", "except", ["catch", "rescue", "handle"]),
    ],
    "Linear Algebra Basics": [
        ("What is the dot product of [1, 2] and [3, 4]?", "11", ["10", "14", "7"]),
        ("A (2x3) matrix times a (3x4) matrix has shape:", "2x4", ["3x3", "4x2", "2x3"]),
        ("Multiplying a matrix A by the identity matrix I gives:", "A", ["0", "I", "the transpose of A"]),
        ("An eigenvector v of A satisfies:", "Av = λv", ["Av = 0 for every A", "Av = vᵀ", "Av = A⁻¹v"]),
    ],
    "Probability & Statistics": [
        ("Probability of heads on one fair coin flip?", "0.5", ["0.25", "0.75", "1"]),
        ("What is the mean of 2, 4 and 6?", "4", ["3", "5", "6"]),
        ("Standard deviation measures:", "the spread of the data", ["the central value", "the sample size", "only the skew"]),
        ("If A and B are independent, P(A and B) equals:", "P(A) · P(B)", ["P(A) + P(B)", "P(A) / P(B)", "P(A) − P(B)"]),
    ],
    "NumPy": [
        ("Which call creates a 2x3 array of zeros?", "np.zeros((2, 3))", ["np.zero(2, 3)", "np.empty[2, 3]", "np.null((2, 3))"]),
        ("Broadcasting lets you:", "operate on arrays of different shapes", ["send arrays over a network", "sort arrays faster", "run loops in parallel only"]),
        ("a.reshape(3, 2) on a 6-element array:", "changes the shape, not the data", ["deletes elements", "always raises an error", "sorts the rows"]),
        ("Which expression gives the mean of each column of a 2D array a?", "a.mean(axis=0)", ["a.mean(axis=1)", "a.sum()", "a.mean(0, 1)"]),
    ],
    "Pandas": [
        ("The main 2D labelled structure in pandas is the:", "DataFrame", ["Series", "ndarray", "Panel"]),
        ("Which accessor selects rows by label?", "df.loc", ["df.iloc", "df.pick", "df.at_index"]),
        ("How do you count missing values per column?", "df.isna().sum()", ["df.missing()", "df.nan()", "df.count_null()"]),
        ("Which function joins two DataFrames on a key?", "pd.merge", ["pd.stack", "pd.melt", "pd.cut"]),
    ],
    "Data Visualization": [
        ("Best chart for the distribution of one numeric variable?", "Histogram", ["Pie chart", "Treemap", "Line chart of row IDs"]),
        ("Which Matplotlib call creates a figure and axes?", "plt.subplots()", ["plt.makefig()", "plt.canvas()", "plt.axes_new()"]),
        ("A scatter plot shows:", "the relationship between two numeric variables", ["share of a total", "category counts only", "time order only"]),
        ("Why label chart axes?", "so the chart can be interpreted", ["to reduce file size", "to speed up rendering", "Python requires it"]),
    ],
    "Machine Learning": [
        ("Supervised learning requires:", "labelled training data", ["no data at all", "only images", "a GPU"]),
        ("Overfitting means the model:", "fits training noise and generalises poorly", ["is too simple to learn anything", "trains too quickly", "has too little memory"]),
        ("Which algorithm predicts a continuous value?", "Linear regression", ["k-means", "Apriori", "Naive Bayes classification only"]),
        ("Why split data into train and test sets?", "to estimate performance on unseen data", ["to double the dataset", "to remove outliers", "to speed up training"]),
    ],
    "Model Evaluation": [
        ("Precision is:", "TP / (TP + FP)", ["TP / (TP + FN)", "TN / (TN + FP)", "(TP + TN) / N"]),
        ("With heavily imbalanced classes, which metric misleads most?", "Accuracy", ["Recall", "F1-score", "Precision-recall curve"]),
        ("Cross-validation:", "repeats training and testing over several splits", ["trains on the test set", "removes the need for a test set", "tunes the learning rate"]),
        ("An ROC AUC of 0.5 means:", "no better than random guessing", ["a perfect model", "always predicts the positive class", "the model is overfitted"]),
    ],
    "Neural Networks": [
        ("An activation function exists to:", "introduce non-linearity", ["store the weights", "load the data", "reduce the batch size"]),
        ("Backpropagation computes:", "gradients of the loss with respect to the weights", ["the training labels", "the number of layers", "the dataset split"]),
        ("A learning rate that is far too high usually causes:", "unstable or diverging training", ["faster, perfect convergence", "zero loss", "fewer parameters"]),
        ("A softmax output layer is used for:", "multi-class probabilities", ["regression targets", "image resizing", "dropout"]),
    ],
    "CNN": [
        ("A convolution layer learns:", "local filters that detect features", ["the class labels", "a lookup table of pixels", "only the image size"]),
        ("A pooling layer:", "downsamples the feature maps", ["adds new channels", "normalises labels", "computes the loss"]),
        ("CNNs are best suited to:", "grid-like data such as images", ["unordered sets of tags", "plain text only", "single numbers"]),
        ("Parameter sharing means:", "the same filter weights are applied at every position", ["every neuron has its own filter", "weights are never updated", "all layers share one bias"]),
    ],
    "RNN & LSTM": [
        ("LSTMs were designed to mitigate:", "vanishing gradients on long sequences", ["overfitting on images", "slow disk access", "class imbalance"]),
        ("Which LSTM gate decides what to discard from the cell state?", "forget gate", ["input gate", "output gate", "reset gate"]),
        ("Recurrent networks take as input:", "sequences", ["only single images", "only scalars", "only graphs"]),
        ("In Keras, return_sequences=True makes an LSTM return:", "the output at every time step", ["only the final output", "the cell weights", "the loss"]),
    ],
    "Capstone Project": [
        ("What is the first step of an ML project?", "Define the problem and the success metric", ["Pick the deepest network", "Deploy a prototype", "Tune hyperparameters"]),
        ("How do you avoid data leakage?", "Fit preprocessing on the training data only", ["Scale using the whole dataset", "Shuffle the labels", "Use the test set for tuning"]),
        ("What helps reproducibility?", "Fixed random seeds and pinned dependencies", ["Using the latest library versions", "Renaming files often", "Training on a faster GPU"]),
        ("Before deploying a model you should:", "validate on held-out data and plan monitoring", ["retrain until training loss is zero", "remove the test set", "skip evaluation"]),
    ],
}


LEVEL_TAG = {1: "beginner", 2: "intermediate", 3: "advanced"}
QUESTION_DIFFICULTY = [1, 1, 2, 3]   # difficulty of a topic's 1st..4th question


def materials_for(name, desc, difficulty, url):
    """One video, notes and exercise at EACH level (1-3) plus one topic quiz, so different students get different items."""
    yt = lambda q: "https://www.youtube.com/results?search_query=" + quote_plus(q)
    search = {1: f"{name} for beginners", 2: f"{name} tutorial", 3: f"{name} advanced concepts"}
    notes = {1: f"Key ideas of {name.lower()} explained simply, with worked examples.",
             2: desc,
             3: f"In-depth reference notes on {name.lower()}: edge cases and best practices."}
    out = []
    for lvl, tag in LEVEL_TAG.items():
        out.append(("video", f"Video lesson ({tag}): {name}", lvl, (12, 18, 25)[lvl - 1], yt(search[lvl]),
                    f"A {tag}-level walkthrough of {name.lower()}."))
        out.append(("notes", f"Notes ({tag}): {name}", lvl, (8, 12, 20)[lvl - 1], url, notes[lvl]))
        out.append(("exercise", f"Practice set ({tag}): {name}", lvl, (20, 30, 45)[lvl - 1], url,
                    f"{tag.capitalize()} hands-on problems on {name.lower()}."))
    out.append(("quiz", f"Topic quiz: {name}", difficulty, 10, "", f"Adaptive quiz on {name.lower()}, matched to your level."))
    return out


# Programming-language courses (Java, C, C++, JavaScript, SQL) are appended after the ML curriculum.
TOPICS += LANG_TOPICS
QUESTIONS.update(LANG_QUESTIONS)
