"""Step 2: add Excel-native features with Excel COM automation (Windows + desktop Excel required).

Adds: What-if Data Tables, Scenario Manager scenarios + summary report, PivotTables, PivotChart,
slicers, a Power Query (loaded to a table), and runs a full recalculation before saving.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pythoncom
import win32com.client as win32

HERE = Path(__file__).resolve().parent
BASE = HERE / "build" / "BrickOps - Manufacturing Portfolio Analysis (base).xlsx"
FINAL = HERE / "BrickOps - Manufacturing Portfolio Analysis.xlsx"
WORK = HERE / "build" / "work.xlsx"

xlDatabase, xlRowField, xlColumnField, xlPageField, xlDataField = 1, 1, 2, 3, 4
xlSum, xlCount = -4157, -4112
xlColumnStacked, xlLine = 52, 4
xlSrcExternal, xlCmdSql = 0, 2

M_QUERY = r'''let
    Data = Excel.CurrentWorkbook(){[Name="tblEquipmentMonthly"]}[Content],
    Equipment = Excel.CurrentWorkbook(){[Name="tblEquipment"]}[Content],
    Typed = Table.TransformColumnTypes(Data, {
        {"Month", type date}, {"Planned hours", type number}, {"Run hours", type number},
        {"Unplanned downtime hours", type number}, {"Blocked hours", type number},
        {"Output", type number}, {"Design output", type number}, {"Rejects", type number}}),
    Joined = Table.NestedJoin(Typed, {"Equipment ID"}, Equipment, {"Equipment ID"}, "Eq", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Joined, "Eq", {"Site ID", "Type"}, {"Site ID", "Equipment type"}),
    Grouped = Table.Group(Expanded, {"Site ID", "Equipment type", "Month", "Unit"}, {
        {"Units", each Table.RowCount(_), Int64.Type},
        {"Planned hours", each List.Sum([Planned hours]), type number},
        {"Run hours", each List.Sum([Run hours]), type number},
        {"Unplanned downtime hours", each List.Sum([Unplanned downtime hours]), type number},
        {"Blocked hours", each List.Sum([Blocked hours]), type number},
        {"Output", each List.Sum([Output]), type number},
        {"Design output", each List.Sum([Design output]), type number},
        {"Rejects", each List.Sum([Rejects]), type number}}),
    Availability = Table.AddColumn(Grouped, "Availability", each if [Planned hours] = 0 then null else [Run hours] / [Planned hours], Percentage.Type),
    Utilisation = Table.AddColumn(Availability, "Capacity utilisation", each if [Design output] = 0 then null else [Output] / [Design output], Percentage.Type),
    RejectRate = Table.AddColumn(Utilisation, "Reject rate", each if [Output] = 0 then null else [Rejects] / [Output], Percentage.Type),
    Sorted = Table.Sort(RejectRate, {{"Site ID", Order.Ascending}, {"Equipment type", Order.Ascending}, {"Month", Order.Ascending}})
in
    Sorted'''


def put(obj, name: str, value) -> None:
    """Set a COM property with the en-US locale so format strings are not localised."""
    dispid = obj._oleobj_.GetIDsOfNames(name)
    obj._oleobj_.Invoke(dispid, 1033, pythoncom.DISPATCH_PROPERTYPUT, 0, value)


def banner(ws, text: str, last_col: str = "M"):
    rng = ws.Range(f"A1:{last_col}1")
    rng.Merge()
    rng.Value = f"  BrickOps  ·  {text}   |   Fictional, synthetic data  ·  Not affiliated with the LEGO Group"
    rng.Interior.Color = 0x261C14  # BGR of #141C26
    rng.Font.Color = 0xFFFFFF
    rng.Font.Name = "Segoe UI Semibold"
    rng.Font.Size = 10
    ws.Rows(1).RowHeight = 22


def title(ws, cell: str, text: str, sub: str | None = None):
    ws.Range(cell).Value = text
    ws.Range(cell).Font.Name = "Segoe UI Semibold"
    ws.Range(cell).Font.Size = 20
    ws.Range(cell).Font.Color = 0x261C14
    if sub:
        c = ws.Range(cell).Offset(2, 1)
        c.Value = sub
        c.Font.Name = "Segoe UI"
        c.Font.Size = 11
        c.Font.Color = 0x695547


def main() -> None:
    shutil.copyfile(BASE, WORK)
    pythoncom.CoInitialize()
    xl = win32.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    xl.ScreenUpdating = False
    wb = None
    try:
        wb = xl.Workbooks.Open(str(WORK))
        xl.CalculateFull()

        # --- What-if Data Tables -------------------------------------------------
        mf = wb.Worksheets("Material Flow")
        mf.Range("F7:I20").Table(None, mf.Range("C12"))
        bc = wb.Worksheets("Business Case")
        bc.Range("F7:L13").Table(bc.Range("C7"), bc.Range("C8"))

        # --- Scenario Manager ---------------------------------------------------
        changing = xl.Union(mf.Range("B6"), mf.Range("C6"), mf.Range("C12"), mf.Range("C13"))
        defaults = [mf.Range(a).Value for a in ("B6", "C6", "C12", "C13")]
        mf.Scenarios().Add("1 Before moulding expansion", changing, [32, 32, 110, 0.95],
                         "32 machines, existing conveyor (before PRJ-002)")
        mf.Scenarios().Add("2 After expansion, existing conveyor", changing, [44, 44, 110, 0.95],
                         "44 machines, existing conveyor: transport becomes the bottleneck")
        mf.Scenarios().Add("3 After expansion + conveyor upgrade", changing, [44, 44, 160, 0.97],
                         "44 machines, To-Be conveyor 160 boxes/h (PRJ-001)")
        mf.Scenarios().CreateSummary(1, xl.Union(mf.Range("B26:C26"), mf.Range("B28:C28"), mf.Range("D26")))
        summary = xl.ActiveSheet
        summary.Name = "Scenario Summary"
        for addr, v in zip(("B6", "C6", "C12", "C13"), defaults):
            mf.Range(addr).Value = v

        # --- PivotTables, PivotChart, slicers -----------------------------------
        anchor = wb.Worksheets("Risk Matrix")
        ca = wb.Worksheets.Add(None, anchor)
        ca.Name = "Cost Analysis"
        ca.Tab.Color = 0xEB6325
        xl.ActiveWindow.DisplayGridlines = False
        banner(ca, "Cost analysis (PivotTable)")
        title(ca, "A2", "Cost analysis")
        ca.Range("A3").Value = "PivotTable on tblCosts with a PivotChart and slicers. Right-click → Refresh after changing data."
        ca.Range("A3").Font.Color = 0x695547
        cache = wb.PivotCaches().Create(xlDatabase, "tblCosts")
        pt = cache.CreatePivotTable(TableDestination="'Cost Analysis'!R6C1", TableName="ptCostByMonth")
        pt.PivotFields("Month").Orientation = xlRowField
        pt.PivotFields("Site ID").Orientation = xlColumnField
        df = pt.AddDataField(pt.PivotFields("Amount"), "Actual cost (EUR)", xlSum)
        put(df, "NumberFormat", "€ #,##0")
        put(pt.PivotFields("Month"), "NumberFormat", "mmm yyyy")
        pt.RowAxisLayout(1)  # tabular
        pt.TableStyle2 = "PivotStyleMedium2"
        try:
            pt.PivotFields("Month").PivotItems  # touch
        except Exception:
            pass

        left = pt.TableRange2.Left + pt.TableRange2.Width + 24
        shape = ca.Shapes.AddChart2(-1, xlColumnStacked, left, 90, 640, 330)
        chart = shape.Chart
        chart.SetSourceData(pt.TableRange1)
        chart.HasTitle = True
        chart.ChartTitle.Text = "Actual cost by month and site"
        put(chart.Axes(2).TickLabels, "NumberFormat", '€ #,##0.0,,"M"')
        put(chart.Axes(1).TickLabels, "NumberFormat", "mmm yy")

        sc1 = wb.SlicerCaches.Add2(pt, "Category")
        sl = sc1.Slicers.Add(ca)
        sl.Name = "slCategory"
        sl.Caption = "Project category"
        sl.Top = 440
        sl.Left = left
        sl.Width = 200
        sl.Height = 230
        sc2 = wb.SlicerCaches.Add2(pt, "Cost type")
        sl = sc2.Slicers.Add(ca)
        sl.Name = "slCostType"
        sl.Caption = "Cost type"
        sl.Top = 440
        sl.Left = left + 215
        sl.Width = 180
        sl.Height = 170
        sc3 = wb.SlicerCaches.Add2(pt, "Project ID")
        sl = sc3.Slicers.Add(ca)
        sl.Name = "slProject"
        sl.Caption = "Project"
        sl.Top = 440
        sl.Left = left + 410
        sl.Width = 160
        sl.Height = 230

        # second pivot: open risks by site and rating
        rcache = wb.PivotCaches().Create(xlDatabase, "tblRisks")
        last_row = pt.TableRange2.Row + pt.TableRange2.Rows.Count + 3
        ca.Cells(last_row - 1, 1).Value = "Open risks by site and rating"
        ca.Cells(last_row - 1, 1).Font.Bold = True
        rpt = rcache.CreatePivotTable(TableDestination=f"'Cost Analysis'!R{last_row + 2}C1", TableName="ptRiskBySite")
        rpt.PivotFields("Status").Orientation = xlPageField
        rpt.PivotFields("Site ID").Orientation = xlRowField
        rpt.PivotFields("Rating").Orientation = xlColumnField
        for item, pos in (("Critical", 1), ("High", 2), ("Medium", 3), ("Low", 4)):
            try:
                rpt.PivotFields("Rating").PivotItems(item).Position = pos
            except Exception:
                pass
        rpt.AddDataField(rpt.PivotFields("Risk ID"), "Risks", xlCount)
        rpt.PivotFields("Status").EnableMultiplePageItems = True
        rpt.PivotFields("Status").PivotItems("Closed").Visible = False
        rpt.TableStyle2 = "PivotStyleMedium9"
        ca.Columns("A").ColumnWidth = 14
        ca.Columns("B:H").ColumnWidth = 12

        # --- Power Query ------------------------------------------------------
        wb.Queries.Add("qSiteEquipmentMonthly", M_QUERY, "Equipment KPIs per site, equipment type and month (BrickOps)")
        es = wb.Worksheets.Add(None, ca)
        es.Name = "Equipment Summary"
        es.Tab.Color = 0xEB6325
        xl.ActiveWindow.DisplayGridlines = False
        banner(es, "Equipment summary (Power Query)", "P")
        title(es, "A2", "Equipment summary")
        es.Range("A3").Value = ("Power Query 'qSiteEquipmentMonthly': joins tblEquipmentMonthly with tblEquipment, groups by site, "
                               "equipment type and month, adds availability, utilisation and reject rate. Data → Refresh All.")
        es.Range("A3").Font.Color = 0x695547
        conn = ("OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;"
                "Location=qSiteEquipmentMonthly;Extended Properties=\"\"")
        lo = es.ListObjects.Add(xlSrcExternal, conn, None, 1, es.Range("A5"))
        lo.QueryTable.CommandType = xlCmdSql
        lo.QueryTable.CommandText = ["SELECT * FROM [qSiteEquipmentMonthly]"]
        lo.QueryTable.Refresh(False)
        lo.Name = "tblSiteEquipmentMonthly"
        lo.TableStyle = "TableStyleMedium2"
        hdr = {lo.HeaderRowRange.Cells(1, i).Value: i for i in range(1, lo.HeaderRowRange.Columns.Count + 1)}
        put(lo.ListColumns(hdr["Month"]).DataBodyRange, "NumberFormat", "mmm yyyy")
        for name in ("Availability", "Capacity utilisation", "Reject rate"):
            put(lo.ListColumns(hdr[name]).DataBodyRange, "NumberFormat", "0.0%")
        for name in ("Planned hours", "Run hours", "Unplanned downtime hours", "Blocked hours", "Output", "Design output", "Rejects"):
            put(lo.ListColumns(hdr[name]).DataBodyRange, "NumberFormat", "#,##0")
        es.Columns("A:Q").AutoFit()

        # --- order, tidy, recalc ---------------------------------------------
        summary.Move(None, es)
        wb.Worksheets("Scenario Summary").Tab.Color = 0xEB6325
        for ws in wb.Worksheets:
            ws.Activate()
            ws.Range("A1").Select()
            xl.ActiveWindow.ScrollRow = 1
            xl.ActiveWindow.ScrollColumn = 1
        wb.Worksheets("Start").Activate()
        xl.CalculateFull()
        wb.RefreshAll()
        xl.CalculateUntilAsyncQueriesDone()
        xl.CalculateFull()

        if FINAL.exists():
            FINAL.unlink()
        wb.SaveAs(str(FINAL), 51)
        print(f"saved {FINAL}")
    finally:
        if wb is not None:
            wb.Close(False)
        xl.Quit()
        pythoncom.CoUninitialize()


if __name__ == "__main__":
    sys.exit(main())
