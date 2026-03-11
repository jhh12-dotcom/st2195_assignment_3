library(DBI)
library(dplyr)
library(RSQLite)

# 1. Setup Connection and Clean Old DB
if (file.exists("airline2.db")) {
  file.remove("airline2.db")
}
conn <- dbConnect(RSQLite::SQLite(), "airline2.db")

# 2. Load Lookup Tables
airports <- read.csv("../airports.csv", header = TRUE, stringsAsFactors = FALSE)
carriers <- read.csv("../carriers.csv", header = TRUE, stringsAsFactors = FALSE)
planes <- read.csv("../plane-data.csv", header = TRUE, stringsAsFactors = FALSE)

dbWriteTable(conn, "airports", airports, append = TRUE)
dbWriteTable(conn, "carriers", carriers, append = TRUE)
dbWriteTable(conn, "planes", planes, append = TRUE)

# 3. Load Flight Data (2000-2005)
for (year in 2000:2005) {
  cat("Processing year:", year, "\n")
  filename <- paste0("../", year, ".csv")
  
  temp_df <- read.csv(filename, header = TRUE, stringsAsFactors = FALSE)
  dbWriteTable(conn, "ontime", temp_df, append = TRUE)
}

# --- 4. Queries via DBI (SQL Notation)
# Example: Carrier with highest number of cancelled flights
q3_dbi <- dbGetQuery(conn, "
  SELECT Description, COUNT(*) AS total_cancelled
  FROM ontime JOIN carriers ON ontime.UniqueCarrier = carriers.Code
  WHERE Cancelled = 1 GROUP BY Description ORDER BY total_cancelled DESC LIMIT 1
")
write.csv(q3_dbi, "q3_dbi.csv", row.names = FALSE)

# --- 5. Queries via dplyr (R Notation) 
# Replicating the same Q3 but using dplyr pipes
ontime_db <- tbl(conn, "ontime")
carriers_db <- tbl(conn, "carriers")

q3_dplyr <- ontime_db %>%
  inner_join(carriers_db, by = c("UniqueCarrier" = "Code")) %>%
  filter(Cancelled == 1) %>%
  group_by(Description) %>%
  summarise(total_cancelled = n()) %>%
  arrange(desc(total_cancelled)) %>%
  head(1) %>%
  collect() # Moves result from DB to R memory

write.csv(q3_dplyr, "q3_dplyr.csv", row.names = FALSE)

dbDisconnect(conn)
cat("R Process Complete. CSVs saved.\n")