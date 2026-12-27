# Sprint 6 retrospective

The local FastAPI server exposes all 16 requested routes. It reads the preserved Sprint 3 snapshot. The health endpoint reports the ten original source tables, and screener filters share the Sprint 3 rule engine. The dashboard screener can use the live API through the sidebar switch. Annual report link flags reflect the saved URL checks.

The five-cluster model uses the requested features, sector-median imputation with a universe-median fallback, StandardScaler and a reproducible KMeans seed. The observed elbow is gradual around five to six clusters. The model uses five as specified. Cluster labels describe the strongest standardized deviations from the centre of the input universe. The smallest cluster contains one company. Centroid distances are in standardized feature units and are used for comparison.

The archive preserves the relative paths in the acceptance checklist. For the financial ratios item, use `data/nifty100_sprint2.db`; the API and dashboard use `data/nifty100_sprint3.db`. The archive includes the supporting files required to open the dashboard and API from the delivered snapshot. Source workbooks remain in the project for ETL rebuilds.

The acceptance checklist records the gates that failed and pending review decisions. The source has ten broad sectors, 787 critical source rows were quarantined in Sprint 1, the ratio output has 1,155 rows, and two Sprint 3 presets miss the five-match target. Sprint 5 produced 91 eligible tearsheets and qualifying signals of both types for 47 companies. Team-lead review and signature are pending.
