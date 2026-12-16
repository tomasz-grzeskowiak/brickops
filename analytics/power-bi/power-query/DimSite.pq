let
    Source = Csv.Document(File.Contents(DataFolder & "\DimSite.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"SiteKey", type text}, {"Site", type text}, {"Region", type text}, {"Country", type text}}, "en-US")
in
    Typed
