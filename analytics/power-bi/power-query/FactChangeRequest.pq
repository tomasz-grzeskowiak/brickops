let
    Source = Csv.Document(File.Contents(DataFolder & "\FactChangeRequest.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"ChangeRequestKey", type text}, {"ProjectKey", type text}, {"Type", type text}, {"Title", type text}, {"Status", type text}, {"CostImpact", type number}, {"ScheduleImpactDays", Int64.Type}, {"SubmittedDate", type date}, {"DecisionDate", type date}, {"ApprovalLeadTimeDays", Int64.Type}}, "en-US")
in
    Typed
