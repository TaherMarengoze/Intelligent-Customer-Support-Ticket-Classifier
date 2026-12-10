Reply Suggestions (add-on)
==========================
Adds a new page "Reply Suggestions" to the dashboard. No existing file was modified.

New files:
  pages/4_Reply_Suggestions.py   the new page (auto-appears in the sidebar menu)
  suggester.py                   search logic (similar past tickets -> their replies)
  requirements_suggestions.txt   extra packages for this page
  ticket_index/                  (copy it here) tickets.parquet + emb.npy, built by the notebook

Install:   pip install -r requirements_suggestions.txt
Run:       python -m streamlit run app.py        (same as before)

To remove the add-on: delete the files listed above. Nothing else is affected.
Note: the first click on "Suggest replies" loads the model (~90 MB download the first time).
