# Week 11 Lab: fast walkthrough

Everything here is finished and tested (46 automatic checks, all PASS, on Streamlit 1.68 / pandas 3.1.2 / bcrypt 5.1, the same versions as your `.venv`).
Follow the steps in order. It takes about 15 minutes to run and check; use the rest of your hour to read the explanation in section 3.

---

## 1. Put the files in place (2 min)

**Do you already have your own `CST1510_CW2` with your Week 10 code and your own API data?**

- **Yes:** copy only the NEW Week 11 files into it. Do **not** overwrite your own `users.py`, `records.py`, `fetch_data.py` or `DATA/`.
  ```
  app_model/session.py
  main.py
  pages/1_Data.py   pages/2_Dashboard.py   pages/3_Manage.py
  practice/practice_app.py   practice/practice_state.py
  ```
  The pages work with **any** columns (they ask the database for column names), so they work with your data too.
  In `pages/2_Dashboard.py`, change the question comment at the top to talk about your own data.
- **No:** use this whole folder. It already holds the Week 10 code and the COVID-19 data.

Check that `.gitignore` contains `practice/` and `DATA/app.db` (this folder's `.gitignore` does).

## 2. Run it (10 min)

Open the VS Code terminal **inside `CST1510_CW2`** (most errors come from running it in the wrong folder).

```bash
python -m pip install -r requirements.txt     # streamlit, pandas, bcrypt, requests
python load_data.py                            # fills DATA/app.db: "Loaded 231 rows ..."
```

**Steps 1 and 2: practice apps**
```bash
streamlit run practice/practice_app.py        # type a name, move the slider: the whole script re-runs
streamlit run practice/practice_state.py      # click 3 times, then press F5: the count goes back to 0
```
Stop each one with `Ctrl + C`.

**Steps 3 to 6: the real app**
```bash
streamlit run main.py
```

Tick these off in the browser:

| Test | Expected |
|---|---|
| Open **Data** in the menu before logging in | "Please log in first" |
| Register, two different passwords | error: passwords do not match |
| Register, 4-letter password | error: at least 8 characters |
| Register properly | green "Registered. You can log in now." |
| Register the same name again | "That username is already taken." |
| Log in, wrong password | "Wrong username or password." |
| Log in properly | "You are logged in as ..." |
| **Data**: search, slider, sort, download | the table changes and the caption shows "Showing X of 231" |
| **Dashboard**: change "Group by" and "Measure" | the metrics, charts and green answer box change |
| **Manage**: add a row, then edit it, then delete it | "Row added." / "Updated." / "Deleted." (check in the "Newest 5 rows" box) |
| **Log out** on the home page | back to the two tabs |

Screenshots of the pages (my own data) are in `docs/screenshots/`.

**Commit:**
```bash
git add .
git commit -m "Week 11: Streamlit app with login and dashboard"
git push
```

---

## 3. What is happening (read this so you can explain it)

### The one big idea: the script re-runs
A Streamlit app is a normal Python file. **Every time the user touches a widget, Streamlit runs the whole file again from the top.**
A widget like `st.slider(...)` both **draws** the slider and **returns** its current value, so the code below it can use that value.

### Why `st.session_state` is needed
Because the file re-runs, normal variables are reset each time. `st.session_state` is a dictionary that **survives reruns** for one browser tab.
That is where the login lives: `logged_in`, `username`, `role`. Pressing F5 starts a **new** session, so it is empty again (that is the Step 2 exercise answer).

### Forms
Normally every keystroke would cause a rerun. Inside `with st.form(...)` nothing runs until the user presses the form's submit button,
so the username and password are sent together, once.

### How the files fit together (the layers)

```
 browser
   |
 main.py, pages/*.py        <- what the user sees: widgets, tables, charts. NO SQL, NO bcrypt.
   |
 app_model/session.py       <- who is logged in (st.session_state)
 app_model/users.py         <- register_user, login_user (bcrypt hashing, Week 9/10)
 app_model/records.py       <- get_all_records, search_records, add/update/delete (SQL, Week 10)
 app_model/db.py            <- connect_database(): opens DATA/app.db
   |
 DATA/app.db (SQLite)       <- tables: users, records
```

The pages only **call functions**. That is why the code was split into the `app_model` package in Week 10: the web pages
do not need to know how passwords are hashed or how SQL is written.

### File by file

**`app_model/session.py`**
- `init_session()` creates the three keys if they do not exist yet (first visit).
- `log_in(username, role)` / `log_out()` set or clear them.
- `require_login()` is the **guard**. Every protected page calls it first. If you are not logged in it shows a warning and calls
  `st.stop()`, which ends the script right there, so the data below is never drawn. Logged in? It writes your name in the sidebar.

**`main.py`** (home page)
- `st.tabs(["Log in", "Register"])` makes two tabs.
- Log in: `login_user(conn, username, password)` returns `(True/False, message)`. On success it reads the user row
  `(id, username, password_hash, role)` with `get_user`, calls `log_in(user[1], user[3])`, then `st.rerun()` so the page
  redraws immediately in its "logged in" state.
- Register: checks the two passwords match (a page job), then `register_user` checks length and duplicate names (a model job).
- Same error message for "no such user" and "wrong password" on purpose: an attacker cannot learn which usernames exist.

**`pages/` folder**
Streamlit turns every file in a folder called exactly `pages`, next to `main.py`, into a menu entry. The number at the start sets the order
and is hidden from the menu (`1_Data.py` shows as "Data").

**`pages/1_Data.py`**
- `get_all_records` reads everything (`try/except` shows a friendly message if `load_data.py` was never run).
- Search: `search_records(conn, column, text)` runs `... WHERE column LIKE ?` with `%text%`. The `?` protects the **value** from SQL injection;
  the **column name** cannot use `?`, so `records.py` checks it against the real column list first (`_check_column`).
- **Exercise (slider):** you choose a number column, `select_dtypes("number")` finds them, and the slider returns a `(low, high)` tuple.
  `df[col].between(low, high)` gives True/False per row and `df[...]` keeps the True rows. The filter only applies after you move the slider,
  and it is skipped when there are no rows or every value is the same (a slider needs two different ends).
- Sort: `df.sort_values(column, ascending=not largest_first)`.
- **Extra:** `st.download_button` downloads exactly the rows on screen as a CSV file.

**`pages/2_Dashboard.py`**
- Splits columns into text (`select_dtypes(exclude="number")`) and number columns (`row_id` removed, since it is not a measurement).
- The sidebar chooses the grouping column and the measure, and a multiselect chooses which groups to keep (`isin`).
- `st.columns(3)` places three `st.metric` boxes side by side; `value_counts()` and `groupby(category)[value].mean()` feed two bar charts.
- **Exercise (my question):** *"Which group has the highest average value?"* For my COVID-19 data: *which `continent` has the highest average `cases`?*
  The page sorts the group averages, shows the winner in a green box (**Europe, 5,279,295.79**) and a top-5 table. It also adds **one more filter**:
  a range slider for the number column.
- **Extra:** text columns are ordered so the one with the **fewest different values** comes first. Without this the default
  grouping is `country`, which is different on every row (231 rows). With it the default is `continent`, a real category.
- **Extra:** clear messages instead of crashes when the table is missing or the data has no text or no number columns.

**`pages/3_Manage.py`**
- Builds the add form **from the column list**: a number box for number columns and a text box for the rest, so it works with any data.
- Edit: `update_record(conn, row_id, column, value)` returns how many rows changed; `0` means that `row_id` does not exist, so it shows an error.
- Delete: the button is `disabled=not sure` until the checkbox is ticked. That is a simple "are you sure?".
- Widgets that would have the same label get a unique `key="..."` (otherwise: `StreamlitDuplicateElementId`).
- **Extra:** whole-number columns (e.g. `significance`, `tsunami`) get a whole-number box, so `7` is saved as `7` and not `7.0`.
- **Extra:** a "Newest 5 rows" box, read **after** the buttons, so you can see your add, edit or delete straight away.

### What `row_id` is
SQLite gives every row a hidden number called `rowid`. `get_all_records` selects it as `row_id`, so you can point at one row to edit or delete it.

---

## 4. Likely questions (short answers)

| Question | Answer |
|---|---|
| Why does the page forget a normal variable? | The script re-runs from the top on every interaction. |
| How does the app know I am logged in on another page? | `st.session_state["logged_in"]`, shared by all pages in the same browser tab. |
| What stops someone opening Data without logging in? | `require_login()` calls `st.stop()` before any data is read. |
| Why no SQL in the pages? | Separation of concerns: pages show things, `app_model` does the data work. Easier to test and change. |
| Where is the password stored? | Only as a bcrypt hash in the `users` table. `login_user` uses `bcrypt.checkpw`. |
| Why `st.rerun()` after logging in? | So the page redraws at once in its "logged in" state, without waiting for another click. |
| Why a form for log in? | So nothing runs until the button is pressed, and both fields arrive together. |
| Why does F5 reset the click count? | Refreshing starts a new session; session state belongs to one session. |

## 5. Common errors

| You see | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'app_model'` | `cd CST1510_CW2` first, then `streamlit run main.py` |
| `ModuleNotFoundError: No module named 'streamlit'` (or bcrypt) | activate your venv, or `python -m pip install -r requirements.txt` |
| "The database has no data yet" | `python load_data.py` |
| The menu has no pages | the folder must be called exactly `pages` and sit next to `main.py` |
| `StreamlitDuplicateElementId` | give one of the two widgets a unique `key="..."` |
| Changes do not show | press `R` in the browser, or click *Rerun* |
