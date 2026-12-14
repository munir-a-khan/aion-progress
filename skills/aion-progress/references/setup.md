# Create a private tracker

Use this only on an explicit creation request. Choose one faction per workbook. Ask which faction if missing. Check for an existing matching tracker before creating a duplicate.

1. Create a private native Google Sheet in the user's own Drive called `AION 2 Progress - Elyos` or `AION 2 Progress - Asmodian`. Keep default private permissions. Make tabs `Route` and the faction name. Use the returned sheet IDs.
2. Read the matching bundled TSV as UTF-8. Copy its five columns to the faction tab starting at C7, including the header. Keep every row in order. Use numbers for levels, plain strings for text and clickable “Quest details” links for the guide URLs. B7 is `Done`. Add native boolean checkboxes starting in B8 through the final quest, initialized to false.
3. Put `AION 2  /  Quest progress` in Route B2 and the faction in B3. Add labels `Last seen`, `Episode`, `Objective` across E5:G5. Leave E6:G6 blank until the first observation. Set B5 to `Checked`. In B6 use `=COUNTIF(Elyos!B8:B,TRUE)` substituting the selected tab name. Set C6 to `of` and D6 to `=COUNTA(Elyos!E8:E)` with the same substitution. Explain in B8 that the total includes optional quests.
4. Put the faction name in B2 of its tab. In E6 write `Current Episode`, F6 gets `=IF(Route!F6="","",Route!F6)` and G6 starts empty. Freeze rows 1–7. Apply formatting to B8:G through the final quest using the first data row as the relative reference.

| Rule | Custom formula | Fill |
| --- | --- | --- |
| Active | `=AND($D8="Episode",$E8=$F$6,$B8=FALSE,$G$6=("Row "&ROW()))` | Gold #FFEAB0 |
| Done | `=$B8=TRUE` | Mint #DDF3E9 |

Use navy #10233C with white bold type for headers and dark text on light cells. Wrap long text. Suggested B:G widths in pixels are 90, 70, 115, 315, 290, 150 for faction rows and 120, 70, 90, 180, 300, 360 for Route. Adjust row heights for wrapping. Avoid merging data cells.

Verify the tab names, formulas, blank status, counts, first and last quest, checkbox validation and both rules. Return a link. A setup-only request ends here.

The indexes cover the initial Global route through level 45. The order, quest names and NPC references use the [AION 2 Tools leveling path](https://aion2.tools/tools/leveling-path) and linked database entries. Optional quests are a selection. If the game has changed, ask for the current quest details before changing the index.
