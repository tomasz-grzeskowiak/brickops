let
    Source = Csv.Document(File.Contents(DataFolder & "\FactEquipmentMonth.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"EquipmentKey", type text}, {"Month", type date}, {"PlannedHours", type number}, {"RunHours", type number}, {"PlannedDowntimeHours", type number}, {"UnplannedDowntimeHours", type number}, {"BlockedHours", type number}, {"Output", type number}, {"DesignOutput", type number}, {"Rejects", type number}, {"Unit", type text}}, "en-US")
in
    Typed
