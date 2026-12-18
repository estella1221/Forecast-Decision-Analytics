// Create text parameter DataFolder with absolute path to the portfolio's data directory; no trailing slash.
// Blank query named LoadCSV (function):
(file as text) as table =>
let Source = Csv.Document(File.Contents(DataFolder & "/" & file),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true])
in Headers

// Separate blank query named Backtest:
let Source = LoadCSV("Backtest.csv"),
    Types = Table.TransformColumnTypes(Source,{{"split",type text},{"origin",type date},{"target",type date},{"horizon",Int64.Type},{"model",type text},{"actual",type number},{"forecast",type number},{"ForecastKey",type text},{"ErrorUSDMillions",type number},{"AbsErrorUSDMillions",type number},{"SquaredError",type number},{"ForecastVersion",type text},{"Unit",type text}},"en-US")
in Types

// Separate query Actuals:
let Source = LoadCSV("Actuals.csv"),
    Types = Table.TransformColumnTypes(Source,{{"date",type date},{"sales_usd_millions",type number}},"en-US")
in Types

// Separate query FutureForecast:
let Source = LoadCSV("FutureForecast.csv"),
    Types = Table.TransformColumnTypes(Source,{{"target",type date},{"horizon",Int64.Type},{"forecast",type number},{"lower",type number},{"upper",type number},{"model",type text},{"forecast_version",type text}},"en-US")
in Types

// Separate query RevenueForecasts:
let Source = LoadCSV("RevenueForecasts.csv"),
    Types = Table.TransformColumnTypes(Source,{{"Title",type text},{"TargetMonth",type text},{"ForecastVersion",type text},{"Model",type text},{"OriginalRevenueUSDMillions",type number},{"ActualRevenueUSDMillions",type number},{"Horizon",Int64.Type},{"RecordType",type text},{"Unit",type text}},"en-US")
in Types

// Separate query AdjustmentScenario:
let Source = LoadCSV("AdjustmentScenario.csv"),
    Types = Table.TransformColumnTypes(Source,{{"OriginalRevenueUSDMillions",type number},{"ActualRevenueUSDMillions",type number},{"AdjustedRevenueUSDMillions",type number},{"Horizon",Int64.Type},{"Title",type text},{"TargetMonth",type text},{"ForecastVersion",type text},{"Model",type text},{"RecordType",type text},{"Unit",type text},{"Scenario",type text}},"en-US")
in Types
