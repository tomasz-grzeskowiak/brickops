let
    Source = Csv.Document(File.Contents(DataFolder & "\FactProjectSnapshot.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"Week", type text}, {"SnapshotDate", type date}, {"ProjectKey", type text}, {"ActualCostToDate", type number}, {"MilestonesCompleted", Int64.Type}, {"MilestonesOverdue", Int64.Type}, {"OpenRisks", Int64.Type}, {"OpenCriticalRisks", Int64.Type}}, "en-US")
in
    Typed
