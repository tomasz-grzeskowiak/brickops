let
    Source = Csv.Document(File.Contents(DataFolder & "\DimProject.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"ProjectKey", type text}, {"Project", type text}, {"ProjectName", type text}, {"SiteKey", type text}, {"Category", type text}, {"Priority", type text}, {"Strategic", type text}, {"Phase", type text}, {"Health", type text}, {"ProjectManager", type text}, {"Sponsor", type text}, {"StartDate", type date}, {"PlannedEndDate", type date}, {"ActualEndDate", type date}, {"Progress", type number}, {"Budget", type number}, {"ForecastAtCompletion", type number}}, "en-US")
in
    Typed
