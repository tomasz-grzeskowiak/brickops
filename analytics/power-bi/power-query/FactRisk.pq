let
    Source = Csv.Document(File.Contents(DataFolder & "\FactRisk.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"RiskKey", type text}, {"ProjectKey", type text}, {"Title", type text}, {"Category", type text}, {"Likelihood", Int64.Type}, {"Impact", Int64.Type}, {"Score", Int64.Type}, {"Rating", type text}, {"ResidualScore", Int64.Type}, {"Status", type text}, {"Owner", type text}, {"IdentifiedDate", type date}, {"ClosedDate", type date}}, "en-US")
in
    Typed
