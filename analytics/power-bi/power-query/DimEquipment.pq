let
    Source = Csv.Document(File.Contents(DataFolder & "\DimEquipment.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is
    Typed = Table.TransformColumnTypes(Promoted, {{"EquipmentKey", type text}, {"SiteKey", type text}, {"EquipmentType", type text}, {"Area", type text}, {"Status", type text}, {"Manufacturer", type text}, {"DesignCapacityPerHour", type number}, {"CapacityUnit", type text}, {"Cavities", Int64.Type}, {"CycleTimeS", type number}}, "en-US")
in
    Typed
