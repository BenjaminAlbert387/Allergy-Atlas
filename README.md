# 🥗 Allergy Atlas

**Explore food allergens across real-world recipes.**

Allergy Atlas is a web-based tool that analyses recipe ingredient data to help users explore the presence of food allergens across different dishes and cuisines.

Search for a dish, select an allergen, and explore how frequently it appears across the recipes in the dataset. The project combines a Python data-processing pipeline with a lightweight, browser-based interface.

<p align="center">
  <a href="https://benjaminalbert387.github.io/allergy-atlas/">
    <strong>🌐 Visit Allergy Atlas</strong>
  </a>
  &nbsp;·&nbsp;
  <a href="https://github.com/BenjaminAlbert387/allergy-atlas">
    <strong>💻 View Source Code</strong>
  </a>
</p>

---

## ✨ Features

- **Dish Search** – Search for dishes and explore their associated allergen information.
- **Allergen Filtering** – Investigate the presence of individual allergens across recipes.
- **Recipe Analysis** – Automatically identify potential allergens from ingredient lists.
- **Cuisine Exploration** – Organise and analyse recipes by their associated cuisines and countries.
- **Source Attribution** – Retain recipe titles, original URLs and website information.
- **Data Visualisation** – Explore allergen frequencies and recipe distributions using processed dataset statistics.
- **Custom Dataset Loading** – Load an updated `data.json` dataset into the web application.

## 🔬 How It Works

Allergy Atlas uses a data-processing pipeline to transform recipe information into a structured dataset that can be explored through the website.

The project has three main stages:

### 1. Recipe Data Collection

Recipe information can be collected through two supported methods:

- **Web crawling:** The Python pipeline discovers recipe pages through website sitemaps and extracts structured recipe information using Schema.org JSON-LD.
- **CSV importing:** Existing recipe datasets can be converted into the project's standard JSONL format.

The crawler checks website `robots.txt` rules, respects crawl delays and uses a minimum two-second interval between requests.

### 2. Allergen Detection

The ingredient analysis system uses Python regular expressions and keyword matching to identify potential allergens.

It includes detection rules for the 14 UK/EU regulated allergen categories:

- Celery
- Cereals containing gluten
- Crustaceans
- Eggs
- Fish
- Lupin
- Milk
- Molluscs
- Mustard
- Peanuts
- Sesame
- Soya
- Sulphur dioxide and sulphites
- Tree nuts

The detection system also includes exclusions for certain false-positive matches and recognition of selected free-from ingredient descriptions.

### 3. Dataset Generation

The pipeline processes the collected recipes and produces a structured `data.json` file.

During processing, it:

- Removes duplicate recipes.
- Analyses ingredient lists for potential allergens.
- Categorises recipes into specific dishes or broader food categories.
- Groups relevant information by cuisine and country.
- Calculates allergen-combination frequencies.
- Retains representative recipes alongside their original source information.

The resulting dataset is used by the web application to present searchable allergen information.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.9+ | Data collection and processing |
| Regular Expressions | Ingredient and allergen detection |
| JSON / JSONL | Recipe storage and dataset generation |
| HTML | Web application structure |
| JavaScript | Browser-side functionality |
| CSS | User interface and styling |
| GitHub Pages | Website hosting |

The Python pipeline uses the standard library, without requiring additional third-party packages.

## 📁 Project Structure

```text
allergy-atlas/
│
├── index.html       # Web application
├── data.json        # Processed recipe and allergen dataset
│
├── allergens.py     # Allergen detection rules
├── pipeline.py      # Recipe collection and data processing
├── split_csv.py     # Utility for splitting large CSV files
│
└── README.md        # Project documentation
```

## ⚙️ Running Locally

### Requirements

- Python 3.9 or later
- A modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/BenjaminAlbert387/allergy-atlas.git
cd allergy-atlas
```

### 2. Run the website

Open `index.html` in your browser.

The application can also be served locally using Python:

```bash
python -m http.server 8000
```

Then visit:

```text
http://localhost:8000
```

### 3. Load the dataset

Use the application's dataset-loading functionality to load `data.json` and explore the processed recipe information.

## 🐍 Data Pipeline

The pipeline supports three main operations.

### Collect recipes from websites

Create a `sites.txt` file containing the domains you want to process, one per line.

```bash
python pipeline.py crawl sites.txt recipes.jsonl --per-site 200
```

The crawler discovers candidate recipe pages through sitemaps and extracts their structured ingredient information.

### Import an existing CSV dataset

```bash
python pipeline.py from-csv recipes.csv recipes.jsonl
```

The default CSV columns are:

- `title`
- `ingredients`
- `link`
- `tags`

The ingredients and tags can be supplied as JSON arrays. Ingredient values can also be semicolon-separated.

Column names can be customised:

```bash
python pipeline.py from-csv recipes.csv recipes.jsonl \
  --title title \
  --ingredients ingredients \
  --url link \
  --tags tags
```

### Generate the processed dataset

```bash
python pipeline.py build recipes.jsonl data.json
```

Optional parameters allow you to customise the dataset generation process:

| Parameter | Default | Description |
|---|---:|---|
| `--min` | 3 | Minimum number of recipes required per group |
| `--cap` | 30 | Maximum representative recipes retained per specific dish |
| `--min-country` | 100 | Minimum recipes required for a country grouping |
| `--generic-cap` | 10 | Maximum representative recipes for generic categories |
| `--split-min` | 150 | Minimum size for keeping a separate country-specific category |
| `--note` | Empty | Additional dataset metadata |

Example:

```bash
python pipeline.py build recipes.jsonl data.json --min 5 --cap 30
```

The generated dataset can then be loaded into the website.

## ⚠️ Important Limitations

Allergy Atlas is an exploratory data-analysis project, **not a medical tool or food-safety certification system**.

- Allergen detection relies on keyword matching rather than laboratory testing or advanced ingredient interpretation.
- Some allergens may be present under alternative names or within ingredients that are not explicitly identified.
- Recipes may not reflect the exact ingredients used by restaurants or individual cooks.
- Recipe datasets may contain incomplete or inconsistent ingredient information.
- The presence or absence of an allergen in the analysed dataset does not establish whether a particular meal is safe.

**Always check ingredient information directly with the manufacturer, cook or restaurant before consuming food if you have an allergy.**

## 🚀 Deployment

The frontend is hosted using GitHub Pages:

**https://benjaminalbert387.github.io/allergy-atlas/**

The application is designed to work in the browser using a generated JSON dataset, with Python handling the more resource-intensive collection and processing stages separately.

## 👨‍💻 Author

**Benjamin Albert**

Computer Science student interested in software engineering, data processing and practical applications of technology.

- GitHub: [@BenjaminAlbert387](https://github.com/BenjaminAlbert387)
- Project: [Allergy Atlas](https://github.com/BenjaminAlbert387/allergy-atlas)
- Live Website: [benjaminalbert387.github.io/allergy-atlas](https://benjaminalbert387.github.io/allergy-atlas/)

---

*Allergy Atlas is an independent software project. It is not affiliated with or endorsed by any food manufacturer, restaurant or allergy organisation.*
