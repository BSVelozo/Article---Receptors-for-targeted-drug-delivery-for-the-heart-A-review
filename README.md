Script "Process_Table_ExpressionAtlas.py" description:
The script reads a tab‑separated file (PECAM1_EA_homo_sapiens.tsv) where rows represent different projects/studies and columns represent individual tissue samples. It performs the following main tasks:
1° - Data loading and cleaning – standardises row and column names.

2° - Tissue exclusion – removes predefined tissues that are either redundant, too specific, or not required.

3° - Project selection – retains only five specific projects of interest.

4° - Tissue name standardisation – maps similar tissue descriptions to a common label (e.g., "adipose gland" and "subcutaneous adipose tissue" → "adipose").

5° - Aggregation of duplicate tissues – for projects where multiple columns map to the same standardised tissue, computes the mean of non‑zero, non‑NA values.

6° - Post‑aggregation cleanup – drops tissues that contain only zeros or missing values across all projects, and replaces any remaining NA with 0.

7° - Output – saves the final processed data as a new TSV file (PECAM1_processed.tsv).


Script "grafico_mapa_corporal.R" description:
The script reads a pre‑processed data file (PECAM1_processed.tsv) that contains PECAM1 expression values for multiple tissues across five different projects. It then:
1° - Computes the mean expression per tissue across all projects.
2° - Standardises tissue names to match the organ identifiers required by gganatogram.
3° - Separates the data into male‑specific and female‑specific anatomical structures.
4° - Creates two anatomical heatmaps (one for each sex) using a common colour scale.
5° - Combines the two plots side‑by‑side and saves the result as a high‑resolution PNG.
