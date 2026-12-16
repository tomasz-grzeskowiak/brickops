let
    Source = Csv.Document(File.Contents(DataFolder & "\FactMilestone.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"MilestoneKey", type text}, {"ProjectKey", type text}, {"Milestone", type text}, {"IsGate", type text}, {"PlannedDate", type date}, {"ActualDate", type date}, {"Status", type text}, {"DaysLate", Int64.Type}}, "en-US")
in
    Typed
