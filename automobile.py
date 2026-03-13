import pandas as pd
from ucimlrepo import fetch_ucirepo 

# 1. Dataset laden
print("Lade Daten von UCI...")
automobile = fetch_ucirepo(id=10) 

# 2. Daten extrahieren (Features X und Targets y)
X = automobile.data.features 
y = automobile.data.targets 

# 3. Features und Targets zu einer Tabelle zusammenfügen
# So hast du alle Spalten (inkl. Zielvariable) in einer Excel-Datei
df_complete = pd.concat([X, y], axis=1)

# 4. Metadaten und Variablen-Info (wie gewünscht)
print("\n--- Metadaten ---")
print(automobile.metadata) 
print("\n--- Variablen-Informationen ---")
print(automobile.variables)

# 5. Export nach Excel
file_name = "automobile_dataset.xlsx"
df_complete.to_excel(file_name, index=False)

print(f"\n✅ Erfolg! Die Datei '{file_name}' wurde erstellt.")