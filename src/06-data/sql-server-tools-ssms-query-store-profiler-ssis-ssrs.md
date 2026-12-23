# SQL Server tools: SSMS, Query Store, Profiler, SSIS, SSRS

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

On Monday morning, users say the orders page is slow. Last week it was fine. Nobody changed the code. Where do you start?

You need the right tool for each job. One tool helps you write queries. Another shows you which query got slow and why. Others move data between systems or build reports. Interviewers ask about these tools to see if you have worked on real production databases, not only on tables in a tutorial.

## The idea in plain words

Think of a hospital. The doctor's desk is where daily work happens. The patient file keeps the history of every visit. The ECG machine watches the heart live. The ambulance moves patients between places. The lab prints reports.

- **SSMS** (SQL Server Management Studio) is the doctor's desk. You write queries and manage the server there.
- **Query Store** is the patient file. It keeps the history of every query and its plans.
- **Profiler and Extended Events** are the ECG. They watch what runs right now.
- **SSIS** (SQL Server Integration Services) is the ambulance. It moves and cleans data between systems.
- **SSRS** (SQL Server Reporting Services) is the lab report. It builds printable, paged reports.

## How it works

1. **SSMS** is a free Windows app. You connect to SQL Server or Azure SQL. You write T-SQL, see execution plans, manage logins, take backups and set up SQL Server Agent jobs. **SQL Server Agent** is the built-in job scheduler.
2. **Query Store** is a feature inside each database. When it is on, SQL Server saves each query's text, its execution plans and its run time stats. You can see which query got slower, and when its plan changed. You can **force** the old good plan.
3. **SQL Server Profiler** is an old tool that captures events live, like each query and its duration. It uses **SQL Trace**, which Microsoft has marked as deprecated. The modern way is **Extended Events** (XEvents). They are lighter and also work in Azure SQL.
4. **SSIS** runs packages. A **package** is a saved workflow (a `.dtsx` file). It has a **control flow** (the order of tasks) and **data flows** (read from a source, change rows, write to a target). This is called **ETL**: extract, transform, load.
5. **SSRS** runs a report server. You design a report (an `.rdl` file) in Report Builder or Visual Studio. Users open it in a browser, export it to PDF or Excel, or get it by email on a schedule.

```mermaid
flowchart LR
    Dev[Developer] -->|writes queries, reads plans| SSMS
    SSMS --> DB[(SQL Server database)]
    DB -->|saves query history and plans| QS[Query Store]
    DB -->|live events| XE[Extended Events / Profiler]
    Files[CSV, Excel, other DBs] -->|ETL| SSIS --> DB
    DB --> SSRS -->|PDF, Excel, email| Users
```

## Code you would write at work

Turn on Query Store for a database (SQL Server 2016 and later). It is on by default for new databases in SQL Server 2022 and in Azure SQL Database:

```sql
ALTER DATABASE Shop SET QUERY_STORE = ON;
ALTER DATABASE Shop SET QUERY_STORE (OPERATION_MODE = READ_WRITE);  -- READ_ONLY stops new data
```

Find the queries that used the most total time. Query Store keeps durations in microseconds:

```sql
SELECT TOP (10)
    q.query_id,
    qt.query_sql_text,
    SUM(rs.count_executions) AS Runs,
    SUM(rs.avg_duration * rs.count_executions) / 1000 AS TotalMs
FROM sys.query_store_query_text qt
JOIN sys.query_store_query q          ON q.query_text_id = qt.query_text_id
JOIN sys.query_store_plan p           ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats rs ON rs.plan_id = p.plan_id
GROUP BY q.query_id, qt.query_sql_text
ORDER BY TotalMs DESC;
```

A query got slow because its plan changed. Force the old plan while you find the real fix:

```sql
EXEC sp_query_store_force_plan @query_id = 42, @plan_id = 7;    -- the plan that was fast
-- Later, after fixing the index or the query:
EXEC sp_query_store_unforce_plan @query_id = 42, @plan_id = 7;
```

Without Query Store, the plan cache DMVs show the costly queries since the last restart. A **DMV** (dynamic management view) is a system view that shows the server's live state:

```sql
SELECT TOP (10)
    qs.execution_count,
    qs.total_worker_time / qs.execution_count AS AvgCpuMicroseconds,
    st.text AS QueryText
FROM sys.dm_exec_query_stats qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st
ORDER BY qs.total_worker_time DESC;   -- the plan cache is cleared on restart
```

Capture slow statements with Extended Events instead of Profiler:

```sql
CREATE EVENT SESSION SlowQueries ON SERVER
ADD EVENT sqlserver.sql_statement_completed
(
    ACTION (sqlserver.sql_text, sqlserver.database_name)
    WHERE duration > 1000000                     -- microseconds, so this is 1 second
)
ADD TARGET package0.event_file (SET filename = N'SlowQueries.xel');

ALTER EVENT SESSION SlowQueries ON SERVER STATE = START;
-- In Azure SQL Database, use ON DATABASE, and the file target writes to Azure Blob Storage.
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| SQL Server 2005 to 2008 R2 | SSMS, Profiler, SSIS and SSRS all exist. Extended Events arrive in 2008, with no SSMS screen yet. SSIS packages are deployed one by one. | "Older teams used Profiler for everything. It was heavy on busy servers." |
| SQL Server 2012 | SSMS gets an Extended Events screen. SSIS gets the project deployment model and the **SSIS catalog** (`SSISDB`). | "We deployed SSIS projects to SSISDB and ran them from SQL Server Agent jobs." |
| SQL Server 2016 | **Query Store** arrives. It is off by default. | "From 2016, I turn Query Store on for every important database." |
| SQL Server 2017 | Query Store also saves wait stats per query. | "Query Store shows what a query waited on, like locks or I/O." |
| SQL Server 2022 | Query Store is on by default for new databases. **Query Store hints** let you add hints without changing code. | "With hints, we fix a plan without a code release." |
| SQL Server 2025 and later | SQL Server 2025 does not ship a new SSRS. Power BI Report Server is the on-premises replacement. SSRS 2022 keeps running old reports. | "For new reports, I check Power BI and Power BI Report Server first." |
| Azure SQL Database | Query Store is on by default. No Profiler; use Extended Events. No SQL Server Agent; use Elastic Jobs, Azure Automation or Azure Data Factory. | "In Azure SQL Database, there is no Agent. We scheduled jobs in Azure Data Factory." |
| Azure SQL Managed Instance | Close to full SQL Server. It has SQL Server Agent. | "Managed Instance is easier for lift-and-shift, because Agent jobs and cross-database queries still work." |
| Other tools | Microsoft has retired Azure Data Studio. It suggests VS Code with the MSSQL extension instead. SSMS is still the main tool on Windows. | "I use SSMS daily. On a Mac, I use VS Code with the MSSQL extension." |

## Interview questions

### Q1. Which SQL Server tools have you used, and for what?

**Say this first:** I use SSMS every day to write queries, read execution plans and manage jobs. For slow queries, I use Query Store and Extended Events. I have also worked with SSIS packages for data loads and SSRS for reports.

<details>
<summary>Deeper answer</summary>

Give one real example for each tool you name. For example:

- **SSMS:** "I read the actual execution plan and found a missing index on `OrderDate`."
- **Query Store:** "A report query got slow after a stats update. Query Store showed a new plan. I forced the old plan, then added the right index."
- **SSIS:** "A nightly package loads a vendor CSV into a staging table, cleans it, then merges it into the main table."
- **SSRS:** "Monthly invoice reports go to the finance team as PDF by email subscription."

Also name the small tools:

- **SQL Server Agent** runs scheduled jobs.
- **Database Engine Tuning Advisor** suggests indexes.
- **Activity Monitor** gives a live view of the server.
- `sqlcmd` runs scripts from the command line, and `bcp` copies data in bulk.

</details>

**Follow-ups:**
- How do you read an execution plan?
- Which tool would you use in Azure SQL Database?

**Avoid saying:** a long list of tools with no example. The interviewer wants proof that you used them.

### Q2. What is Query Store, and how does it help?

**Say this first:** Query Store is a feature inside a database that saves the history of queries, their plans and their run time stats. It helps you find which query got slow and whether its plan changed. You can force an older, faster plan with one command.

<details>
<summary>Deeper answer</summary>

Query Store saves three things:

1. **Query text** and a query ID.
2. **Plans** for each query, with a plan ID.
3. **Runtime stats** in time windows: duration, CPU, reads and run count. Since 2017, wait stats too.

SSMS has built-in Query Store reports. The most useful are "Regressed Queries", "Top Resource Consuming Queries" and "Queries With Forced Plans".

A forced plan is a quick fix. The real fix is usually an index, better statistics or a rewritten query. Unlike the plan cache, Query Store data survives a restart.

</details>

**Follow-ups:**
- What is a plan regression? (the same query gets a new, slower plan)
- What is parameter sniffing, and how does Query Store help?

**Avoid saying:** "Query Store makes queries faster by itself." It records history. In Azure, automatic tuning can force plans for you, but that is a separate setting.

### Q3. What is SQL Server Profiler, and what should you use instead?

**Say this first:** Profiler is an old tool that captures live events, like every query that runs and how long it takes. It is built on SQL Trace, which is deprecated and heavy on busy servers. Today I use Extended Events, which are lighter and also work in Azure SQL.

<details>
<summary>Deeper answer</summary>

Profiler was popular for finding slow queries, deadlocks and the exact SQL that an app sends. Its trace can slow a busy production server.

**Extended Events** do the same jobs with less overhead:

- Filter on the server side, like `duration > 1000000` microseconds.
- Write to a file and read it later in SSMS.
- The built-in `system_health` session already records deadlock graphs. You can read the last deadlock without setting anything up.

In SSMS, the **XEvent Profiler** node gives a live view that feels like Profiler, but it uses Extended Events.

</details>

**Follow-ups:**
- How would you find a deadlock that happened last night? (the `system_health` session)
- How do you see the SQL that EF Core sends? (EF Core logging, or an Extended Events session)

**Avoid saying:** "We run Profiler on production all day." It can hurt performance.

### Q4. What is SSIS, and when would you use it?

**Say this first:** SSIS is the ETL tool of SQL Server. ETL means extract data from a source, transform it, and load it into a target. I use it for scheduled data loads, like importing vendor files every night into SQL Server.

<details>
<summary>Deeper answer</summary>

Key parts of a package:

- **Connection managers:** how to reach each source and target.
- **Control flow:** the order of tasks, like "download file", "run data flow", "send email".
- **Data flow:** source, then transformations (lookup, derived column, conditional split), then destination.
- **Variables and parameters:** values you change per environment.
- **Event handlers:** what to do on error.

You build packages in Visual Studio with the SSIS projects extension. You deploy them to the SSIS catalog (`SSISDB`). A SQL Server Agent job runs them on a schedule.

In Azure, **Azure Data Factory** is the main ETL service. It can run old SSIS packages through the **Azure-SSIS Integration Runtime**. New pipelines are usually built in Data Factory directly.

</details>

**Follow-ups:**
- How do you handle bad rows in a data flow? (error output to an error table)
- What is the difference between a full load and an incremental load?

**Avoid saying:** "SSIS is for backups." Backups are a database task, not ETL.

### Q5. What is SSRS?

**Say this first:** SSRS is the reporting server of SQL Server. You design paged reports with parameters, charts and tables. Users open them in a browser, export them to PDF or Excel, or get them by email through subscriptions.

<details>
<summary>Deeper answer</summary>

Main parts:

- **Report definition (`.rdl`):** the layout, data sets and parameters.
- **Data source:** usually a SQL Server connection. A stored procedure often feeds each data set.
- **Report server and web portal:** where reports live and run.
- **Subscriptions:** scheduled delivery by email or to a file share.

SSRS reports are **paginated reports**. They are built for printing, like invoices and statements. **Power BI** is built for interactive dashboards. Power BI can also host paginated reports. SQL Server 2025 does not ship a new SSRS. Power BI Report Server takes its place on-premises.

</details>

**Follow-ups:**
- How do you pass a parameter from a .NET app to a report?
- SSRS or Power BI: how do you choose?

**Avoid saying:** "SSRS and Power BI are the same." One is for paged, printable reports. The other is for interactive analysis.

### Q6. A query was fast last week and slow today. How do you find out why?

**Say this first:** I open the Query Store "Regressed Queries" report and look for a plan change. If the plan changed, I compare the old and new plans. I force the good plan as a quick fix, then find the real cause, like stale statistics or a missing index.

<details>
<summary>Deeper answer</summary>

My steps:

1. **Is it slow right now?** Check `sys.dm_exec_requests` for blocking and waits.
2. **Did the plan change?** Use Query Store. Compare duration per plan over time.
3. **Why did it change?** Common causes: parameter sniffing, a statistics update, a new index, a dropped index, or a change in data size.
4. **Quick fix:** force the old plan with `sp_query_store_force_plan`.
5. **Real fix:** add or change an index, update statistics, or rewrite the query.
6. **Check later:** confirm in Query Store that the new plan stays fast.

In Azure SQL, I also check the **Query Performance Insight** page in the Azure portal and the automatic tuning advice.

</details>

**Follow-ups:**
- What is parameter sniffing?
- How do you look for blocking?

**Avoid saying:** "I restart the server." It clears the cache, hides the cause and the problem comes back.

### Q7. How do you deploy database changes with Azure DevOps?

**Say this first:** We keep the schema in a SQL database project in Git. The build creates a **DACPAC**, which is a file that describes the whole schema. The release pipeline uses SqlPackage to publish the DACPAC to Azure SQL, after a review of the change script.

<details>
<summary>Deeper answer</summary>

Two common styles:

- **State-based (DACPAC):** the project holds the wanted final schema. SqlPackage compares it with the target and builds the change script. Azure DevOps has a built-in task for Azure SQL DACPAC deployment.
- **Migration-based:** each change is a numbered script, or an EF Core migration. The pipeline runs new scripts in order.

Good habits:

- Generate the script first and review it in a pull request for production.
- Block data loss by default. SqlPackage can stop when a change would drop data.
- Use a service connection or managed identity, not a password in the YAML.

</details>

**Follow-ups:**
- EF Core migrations or DACPAC: which do you prefer?
- How do you roll back a bad schema change?

**Avoid saying:** "We run scripts by hand in SSMS on production." It works once, but it is not repeatable.

## Mistakes in real projects

1. **Query Store is off or full.** When Query Store reaches its size limit, it switches to read-only and stops saving new data. Fix: check `actual_state_desc` in `sys.database_query_store_options`, and raise `MAX_STORAGE_SIZE_MB`.
2. **Profiler on a busy production server.** The trace slows every query. Fix: use an Extended Events session with a server-side filter.
3. **A forced plan stays forever.** The data changes and the forced plan becomes the slow one. Fix: treat forcing as temporary, and track forced plans in the "Queries With Forced Plans" report.
4. **SSIS packages with passwords inside.** Moving them between environments breaks or leaks secrets. Fix: use SSISDB environments and parameters. In Azure, use Key Vault.
5. **Agent jobs with no alerts.** A nightly job fails for a week and nobody knows. Fix: set job failure notifications, or send alerts to the team channel.

## Compare with

| | Query Store | Extended Events / Profiler | DMVs (`sys.dm_exec_query_stats`) |
| --- | --- | --- | --- |
| What it shows | History of queries and plans over days | Live events as they happen | Plan cache stats right now |
| Survives a restart | Yes, saved in the database | Only what you saved to a file | No |
| Best for | "It was fast last week" | Deadlocks, exact SQL, errors | Quick check of top queries |
| Works in Azure SQL Database | Yes, on by default | Extended Events yes, Profiler no | Yes |

## Where I used this

- Which tools do you open every week? Pick one real problem you solved with each.
- Did you ever force a plan, or find a plan regression? What was the real fix afterwards?
- Did your project have SSIS packages or SSRS reports? What did they do and who used them?
- How are database changes deployed in your Azure DevOps pipelines today?

## Remember this

- SSMS = daily work. Query Store = query and plan history. Extended Events = live capture.
- Profiler is old and heavy. Use Extended Events, mainly in production and in Azure SQL.
- Query Store came in 2016. It is on by default in SQL Server 2022 and Azure SQL Database.
- SSIS = ETL packages run by SQL Server Agent. In Azure, use Azure Data Factory.
- SSRS = paginated, printable reports. Power BI = interactive dashboards.
