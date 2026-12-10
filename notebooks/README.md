# Notebooks Index

This folder contains the 6 main notebooks for the AI-Powered Support Ticket Triage pipeline:

1. **Data Cleaning:** [`pre-cleaned datasetpolaris Dataset.ipynb`](./pre-cleaned%20datasetpolaris%20Dataset.ipynb) — Cleans and prepares the Polaris dataset.
2. **Model 1 (Routing):** [`polaris-support-tickets-v2.ipynb`](./polaris-support-tickets-v2.ipynb) — Main department routing (`routing_dashboard_data.csv`).
3. **Model 2 (Priority):** [`priority_polaris Dataset.ipynb`](./priority_polaris%20Dataset.ipynb) — Urgency prediction (`priority_results.csv`).
4. **Model 3 (Sentiment):** [`Sentiment Analysis_polaris Dataset.ipynb`](./Sentiment%20Analysis_polaris%20Dataset.ipynb) — Customer emotion (`sentiment_results.csv`).
5. **Model 4 (Ticket Type):** [`Ticket Type Classification_polaris Dataset.ipynb`](./Ticket%20Type%20Classification_polaris%20Dataset.ipynb) — Ticket category (`type_results.csv`).
6. **Model 5 (Sub-Routing / Topic):** [`topic_polaris_dataset.ipynb`](./topic_polaris_dataset.ipynb) — Technical sub-team (`sub_routing_results.csv`).
7. **Smart Replies (Reply Suggestions):** [`ticket_suggester.ipynb`](./ticket_suggester.ipynb) — Finds the most similar past tickets (sentence embeddings + cosine similarity) and suggests their replies to the agent. Built on the Tobi-Bueck customer-support dataset (not Polaris); includes cleaning, index building and evaluation. Builds the `ticket_index/` folder used by the dashboard's 💬 Smart Replies page.