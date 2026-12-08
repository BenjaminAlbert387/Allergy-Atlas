# 🥗 Allergy Atlas

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/FOOD-EXPLORATION-2D6A4F?style=for-the-badge](https://img.shields.io/badge/FOOD-EXPLORATION-2D6A4F?style=for-the-badge)" />
&#x20; \<img src="[https://img.shields.io/badge/ALLERGEN-AWARENESS-DDA15E?style=for-the-badge](https://img.shields.io/badge/ALLERGEN-AWARENESS-DDA15E?style=for-the-badge)" />
&#x20; \<img src="[https://img.shields.io/badge/POWERED_BY-PYTHON-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/POWERED_BY-PYTHON-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" />
\</p>

\<h3 align="center">Explore the world's cuisine. Discover what's inside.\</h3>

\<p align="center">
&#x20; A data-driven platform exploring recipes, ingredients and food allergens across international cuisines.
\</p>

\<p align="center">
&#x20; \<a href="[https://benjaminalbert387.github.io/allergy-atlas/](https://benjaminalbert387.github.io/allergy-atlas/)">
&#x20;   \<img src="[https://img.shields.io/badge/🌍\_EXPLORE_ALLERGY_ATLAS-Visit_the_website-2D6A4F?style=for-the-badge](https://img.shields.io/badge/🌍_EXPLORE_ALLERGY_ATLAS-Visit_the_website-2D6A4F?style=for-the-badge)" />
&#x20; \</a>
&#x20; \<a href="[https://github.com/BenjaminAlbert387/allergy-atlas](https://github.com/BenjaminAlbert387/allergy-atlas)">
&#x20;   \<img src="[https://img.shields.io/badge/⌘\_SOURCE_CODE-View_on_GitHub-343A40?style=for-the-badge](https://img.shields.io/badge/⌘_SOURCE_CODE-View_on_GitHub-343A40?style=for-the-badge)" />
&#x20; \</a>
\</p>

---

## 🌍 The project

Food connects cultures, but understanding what's in a dish isn't always straightforward.

**Allergy Atlas** brings together recipe data from around the world and analyses ingredients to identify potential food allergens. Explore dishes by country, browse their recipes and investigate allergen patterns through an interactive web application.

Built with Python, JavaScript and a structured recipe dataset, the project combines data collection, processing and visual exploration in one platform.

---

## ✨ What can you do?

\<table>
&#x20; \<tr>
&#x20;   \<td width="50%">
&#x20;     \<h3>🔎 Discover dishes\</h3>
&#x20;     Explore dishes from different countries and culinary traditions.
&#x20;   \</td>
&#x20;   \<td width="50%">
&#x20;     \<h3>🍽️ Browse recipes\</h3>
&#x20;     Access the complete indexed recipe collection for each dish.
&#x20;   \</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td width="50%">
&#x20;     \<h3>🧪 Identify allergens\</h3>
&#x20;     Analyse recipe ingredients against 14 regulated allergen categories.
&#x20;   \</td>
&#x20;   \<td width="50%">
&#x20;     \<h3>📊 Explore statistics\</h3>
&#x20;     Investigate allergen frequencies and combinations across the dataset.
&#x20;   \</td>
&#x20; \</tr>
&#x20; \<tr>
&#x20;   \<td width="50%">
&#x20;     \<h3>🎨 Explore by country\</h3>
&#x20;     Discover country-specific cuisine and flag-inspired website themes.
&#x20;   \</td>
&#x20;   \<td width="50%">
&#x20;     \<h3>🔗 Trace recipe sources\</h3>
&#x20;     Retain original recipe titles, references and source URLs where available.
&#x20;   \</td>
&#x20; \</tr>
\</table>

---

## 🧬 The 14 allergens

Allergy Atlas uses a rule-based detection engine to identify the 14 UK/EU regulated food allergen categories.

|     | Allergen                          | Example ingredients              |
| :-: | --------------------------------- | -------------------------------- |
|  🌿 | **Celery**                        | Celery, celeriac                 |
|  🌾 | **Cereals containing gluten**     | Wheat, barley, rye               |
|  🦐 | **Crustaceans**                   | Prawns, shrimp, crab             |
|  🥚 | **Eggs**                          | Eggs, mayonnaise                 |
|  🐟 | **Fish**                          | Salmon, tuna, cod                |
|  🌱 | **Lupin**                         | Lupin, lupine, lupini            |
|  🥛 | **Milk**                          | Butter, cheese, cream, whey      |
|  🦪 | **Molluscs**                      | Mussels, oysters, squid          |
|  🟡 | **Mustard**                       | Mustard, Dijon                   |
|  🥜 | **Peanuts**                       | Peanuts, groundnuts              |
|  ⚪  | **Sesame**                        | Sesame seeds, tahini             |
|  🫘 | **Soya**                          | Tofu, miso, soybeans             |
|  🍇 | **Sulphur dioxide and sulphites** | Wine, dried fruit, preservatives |
|  🌰 | **Tree nuts**                     | Almonds, walnuts, cashews        |

### How detection works

The detection engine combines regular expressions with ingredient-specific keyword rules.

It also includes:

- **False-positive exclusions** – Avoids selected incorrect matches, such as identifying coconut milk as dairy milk.
- **Free-from recognition** – Recognises selected descriptions such as gluten-free, dairy-free and vegan.
- **Ingredient-level matching** – Identifies which ingredient lines trigger allergen matches.
- **Recipe-level aggregation** – Combines ingredient matches into recipe-level allergen results.
- **Caching** – Reduces repeated processing of identical ingredient lines.
- **Dish-based inference** – Certain allergens can be inferred from a dish name when they may be absent from the ingredient list.

\<blockquote>   \<strong>Important:\</strong> Allergen detection is rule-based, not machine learning. It identifies potential allergens from available recipe information and cannot guarantee food safety. \</blockquote>

---

## ⚙️ Behind the scenes

Allergy Atlas uses a Python pipeline to turn recipe information into a structured dataset for the website.

\<pre>   RECIPE SOURCES          CSV DATASETS         │                      │         ▼                      ▼      WEB CRAWLER          CSV IMPORTER         │                      │         └──────────┬───────────┘                    ▼            RECIPE NORMALISATION                    │                    ▼            DUPLICATE HANDLING                    │                    ▼            ALLERGEN DETECTION                    │                    ▼           DISH CLASSIFICATION                    │                    ▼             DATASET BUILDER                    │                    ▼                data.json                    │                    ▼            ALLERGY ATLAS WEBSITE \</pre>

### 1. Collect

Recipe information can enter the pipeline through two methods:

**Web crawling**

- Discovers recipe pages through website sitemaps.
- Extracts structured `Schema.org Recipe` data from JSON-LD.
- Retrieves recipe titles, ingredients and original URLs.
- Checks `robots.txt` restrictions and respects crawl delays.
- Enforces a minimum two-second interval between requests.
- Skips URLs already present in the existing JSONL output.

**CSV importing**

- Imports existing recipe datasets.
- Supports configurable column names.
- Accepts JSON arrays or semicolon-separated ingredient lists.
- Maps cuisine tags to countries using predefined mappings.

### 2. Process

Collected recipes are normalised and analysed.

The pipeline:

- Removes duplicate recipes using URLs or titles.
- Filters recipes with insufficient ingredient information.
- Matches recipes against predefined dish patterns.
- Assigns unmatched recipes to broader food categories.
- Detects potential allergens in ingredient lists.
- Calculates allergen-combination frequencies.
- Associates cuisine tags with countries.
- Groups smaller country-specific categories where appropriate.

### 3. Preserve the recipe collection

A key feature of the pipeline is the separation of the complete recipe index from detailed recipe records.

| Dataset field | What it stores                                                                                                                 |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `src`         | The complete list of accepted recipe source entries, including titles, references and allergen masks.                          |
| `recipes`     | A smaller selection of detailed recipe records containing full available ingredient lists and ingredient-level allergen masks. |

The complete `src` index is not restricted by the detailed recipe sampling limits.

The `recipes` field uses reservoir sampling to retain a smaller selection of detailed records. This keeps the generated dataset more manageable while preserving the complete indexed recipe collection.

### 4. Generate

The pipeline exports the processed information into `data.json`.

The dataset includes:

| Field         | Description                                              |
| ------------- | -------------------------------------------------------- |
| `generated`   | Dataset generation timestamp                             |
| `note`        | Optional dataset metadata                                |
| `allergens`   | Supported allergen categories                            |
| `dishes`      | Dish and food-category collections                       |
| `countries`   | Country-level allergen-combination statistics            |
| `urlTemplate` | Optional template for reconstructing compact recipe URLs |

---

## 🛠️ Technology

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white](https://img.shields.io/badge/Python-3776AB?style=flat-square\&logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white](https://img.shields.io/badge/HTML5-E34F26?style=flat-square\&logo=html5\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white](https://img.shields.io/badge/CSS3-1572B6?style=flat-square\&logo=css3\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square\&logo=javascript\&logoColor=black)" />   \<img src="[https://img.shields.io/badge/JSON-000000?style=flat-square&logo=json&logoColor=white](https://img.shields.io/badge/JSON-000000?style=flat-square\&logo=json\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/GitHub_Pages-222222?style=flat-square&logo=githubpages&logoColor=white](https://img.shields.io/badge/GitHub_Pages-222222?style=flat-square\&logo=githubpages\&logoColor=white)" /> \</p>

| Technology              | Role                                        |
| ----------------------- | ------------------------------------------- |
| **Python 3.9+**         | Recipe collection and data processing       |
| **Regular Expressions** | Ingredient matching and allergen detection  |
| **HTML5**               | Application structure                       |
| **CSS3**                | Styling and responsive layout               |
| **JavaScript**          | Search, filtering and dataset interaction   |
| **JSON / JSONL**        | Dataset storage and intermediate processing |
| **GitHub Pages**        | Static website hosting                      |

The Python pipeline uses the standard library and does not require third-party Python packages.

---

## 🚀 Run it locally

### Requirements

- Python 3.9 or later
- Git
- A modern web browser

**1. Clone the repository**

```bash
git clone https://github.com/BenjaminAlbert387/allergy-atlas.git
cd allergy-atlas
```

**2. Start a local server**

```bash
python -m http.server 8000
```

**3. Open the website**

Visit:

```text
http://localhost:8000
```

Load `data.json` using the website's dataset-loading functionality.

---

## 🐍 Using the pipeline

### Web crawling

Create a `sites.txt` file containing the domains to crawl:

```text
example.com
another-example.com
```

Run the crawler:

```bash
python pipeline.py crawl sites.txt recipes.jsonl
```

Optional per-site limit:

```bash
python pipeline.py crawl sites.txt recipes.jsonl --per-site 200
```

The default maximum is 200 candidate recipe pages per website.

### CSV importing

Import an existing dataset:

```bash
python pipeline.py from-csv recipes.csv recipes.jsonl
```

Default column names:

| Argument        | Default       |
| --------------- | ------------- |
| `--title`       | `title`       |
| `--ingredients` | `ingredients` |
| `--url`         | `link`        |
| `--tags`        | `tags`        |

Custom column names:

```bash
python pipeline.py from-csv recipes.csv recipes.jsonl \
  --title title \
  --ingredients ingredients \
  --url link \
  --tags tags
```

An optional URL template can reconstruct recipe links using `{slug}` and `{id}` placeholders:

```bash
python pipeline.py from-csv recipes.csv recipes.jsonl \
  --url-template "https://www.food.com/recipe/{slug}-{id}"
```

### Build the dataset

```bash
python pipeline.py build recipes.jsonl data.json
```

#### Configuration options

| Argument        | Default | Description                                                             |
| --------------- | ------: | ----------------------------------------------------------------------- |
| `--min`         |     `1` | Minimum recipes required to retain a group                              |
| `--cap`         |    `12` | Maximum detailed records per specific dish                              |
| `--min-country` |   `100` | Minimum recipes required for a country-level statistics entry           |
| `--generic-cap` |     `6` | Maximum detailed records per generic category                           |
| `--split-min`   |   `150` | Minimum size for a country-specific generic category to remain separate |
| `--note`        |   Empty | Optional dataset metadata                                               |

For example:

```bash
python pipeline.py build recipes.jsonl data.json --min 3 --cap 20
```

**Note:** Increasing `--cap` or `--generic-cap` increases the number of detailed recipe records retained. These options do not limit the complete source index stored in `src`.

---

## 📁 Project structure

```text
allergy-atlas/
│
├── index.html       # Main web application
├── data.json        # Generated recipe and allergen dataset
│
├── allergens.py     # Allergen detection engine
├── pipeline.py      # Recipe collection and processing
├── split_csv.py     # CSV dataset utility
│
└── README.md        # Project documentation
```

---

## ⚠️ Limitations and food safety

Allergy Atlas is an exploratory data tool, not a food-safety certification system.

Its results are limited by the quality of the recipe data and the detection rules.

- **Keyword matching:** Ingredient descriptions can be ambiguous or use unexpected terminology.
- **Missing information:** Recipe sources may omit ingredients or components.
- **Recipe variations:** Ingredients differ between versions, restaurants and manufacturers.
- **Cross-contamination:** The dataset cannot determine whether food has been exposed to allergens during preparation.
- **Implied allergens:** Dish-name inferences may not apply to every recipe variation.
- **Detailed recipe sampling:** The full source index is retained, but only selected recipes have their full ingredient details stored in the generated dataset.

\<blockquote>   \<strong>Food allergy warning\</strong>

An allergen not appearing in the results does not mean a dish is safe to eat.

Anyone with a food allergy should always verify ingredients and potential cross-contamination directly with the manufacturer, cook or restaurant.

\</blockquote>

---

## 🌐 Links

\<p align="center">   \<a href="[https://benjaminalbert387.github.io/allergy-atlas/](https://benjaminalbert387.github.io/allergy-atlas/)">     \<strong>🌍 Live Website\</strong>   \</a>   \&nbsp; • \&nbsp;   \<a href="[https://github.com/BenjaminAlbert387/allergy-atlas](https://github.com/BenjaminAlbert387/allergy-atlas)">     \<strong>💻 GitHub Repository\</strong>   \</a>   \&nbsp; • \&nbsp;   \<a href="[https://github.com/BenjaminAlbert387](https://github.com/BenjaminAlbert387)">     \<strong>👨‍💻 Author Profile\</strong>   \</a> \</p>

---

\<p align="center">
&#x20; \<strong>🥗 ALLERGY ATLAS\</strong>
&#x20; \<br />
&#x20; \<em>Explore food. Understand ingredients. Discover the world.\</em>
\</p>

*Allergy Atlas is an independent software project. It is not affiliated with or endorsed by any food manufacturer, restaurant or allergy organisation.*
