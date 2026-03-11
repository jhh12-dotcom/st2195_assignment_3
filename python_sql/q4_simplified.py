import sqlite3
import pandas as pd

conn = sqlite3.connect('airline2.db')

query = '''
SELECT 
    carriers.Description,
    CAST(sum_vals.total_cancelled AS FLOAT) / sum_vals.total_flights AS cancellation_ratio
FROM (
    SELECT 
        UniqueCarrier, 
        SUM(Cancelled) AS total_cancelled, 
        COUNT(*) AS total_flights
    FROM ontime
    GROUP BY UniqueCarrier
) AS sum_vals
JOIN carriers ON sum_vals.UniqueCarrier = carriers.Code
ORDER BY cancellation_ratio DESC
LIMIT 1;
'''

print("Running Simplified Q4 Query...")
df = pd.read_sql(query, conn)

# Save result
df.to_csv('q4_simplified_result.csv', index=False)
print("Result saved to q4_simplified_result.csv")

conn.close()