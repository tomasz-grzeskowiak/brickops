let
    Source = Csv.Document(File.Contents(DataFolder & "\FactIssue.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"IssueKey", type text}, {"ProjectKey", type text}, {"Title", type text}, {"Severity", type text}, {"Status", type text}, {"RaisedDate", type date}, {"ResolvedDate", type date}}, "en-US")
in
    Typed
