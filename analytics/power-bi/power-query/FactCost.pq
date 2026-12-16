let
    Source = Csv.Document(File.Contents(DataFolder & "\FactCost.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"TransactionKey", type text}, {"ProjectKey", type text}, {"Date", type date}, {"CostCategory", type text}, {"Amount", type number}}, "en-US")
in
    Typed
