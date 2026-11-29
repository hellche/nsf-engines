# Step 7d. Profile v4 by technology and report line, core and broad (NEO-SMART)
#
# 07_metrics.R gives one number per profile; v4 also needs the lines that are reported apart (Chemicals, C10M).
# Patents: 2021-2025 grants, LQ as in 07_metrics.R. Papers: works of the knowledge-producer partners with a topic
# of the line (works_institutions.csv of v4_broad); "strict" = articles, reviews, conference papers and chapters
# up to 2025, without works whose only partner is Argonne (outside the region). A work or patent counts once per line; lines overlap, so
# they must not be added up.
#
# Input:  tech_profile_v4.csv, profile_v4_broad/works_institutions.csv, PATENT_DIR
# Output: data/processed/profile_v4_lines.csv

library(dplyr)
library(tidyr)
library(stringr)
library(readr)
library(purrr)
library(here)
library(arrow)
source(here("R", "regions.R"))

patent_dir <- Sys.getenv("PATENT_DIR", "/Users/elenachechik/Desktop/india/patent/data")
engine <- "NEO-SMART"
prof <- read_csv(here("data", "processed", "tech_profile_v4.csv"), show_col_types = FALSE) |>
  filter(engine_name == engine) |> mutate(code = str_remove(item_id, "/.*$"))
works <- read_csv(here("data", "processed", "profile_v4_broad", "works_institutions.csv"), show_col_types = FALSE) |>
  filter(engine_name == engine) |>
  mutate(strict = type %in% c("article", "review", "conference-paper", "book-chapter") & year <= 2025 &
           !str_detect(str_squish(partners_on_work), "^Argonne[^;]*$"))
work_topics <- works |> select(work_id, topics) |> separate_longer_delim(topics, ";")

inv    <- load_inventor_geo(patent_dir)
us_ids <- unique(inv$patent_id)
reg    <- unique(in_region(inv, load_regions() |> filter(engine_name == engine))$patent_id)
cpc <- bind_rows(
  read_tsv_arrow(file.path(patent_dir, "raw", "cpc_official_24_25.tsv"),
                 col_select = c("patent_id", "cpc_subclass", "cpc_group")) |>
    mutate(patent_id = as.character(patent_id), cpc_main = str_remove(cpc_group, "/.*$")) |>
    select(patent_id, cpc_subclass, cpc_main),
  read_parquet(file.path(patent_dir, "2021_23", "cpc_21_23.parquet"))) |>
  filter(cpc_subclass %in% str_sub(prof$code[prof$kind == "cpc"], 1, 4)) |> distinct()

count_line <- function(p) {
  cc  <- p |> filter(kind == "cpc")
  hit <- intersect(cpc$patent_id[cpc$cpc_subclass %in% cc$code[cc$level == "subclass"] |
                                   cpc$cpc_main %in% cc$code[cc$level == "group"]], us_ids)
  r   <- length(intersect(hit, reg))
  ids <- unique(work_topics$work_id[work_topics$topics %in% p$item_id[p$kind == "oa"]])
  w   <- works |> filter(work_id %in% ids)
  tibble(items = nrow(p), cpc_items = nrow(cc), topics = sum(p$kind == "oa"),
         pat_region = r, pat_us = length(hit),
         lq = round((r / length(reg)) / (length(hit) / length(us_ids)), 2),
         papers = n_distinct(w$work_id), papers_region = n_distinct(w$work_id[w$any_in_region]),
         papers_strict = n_distinct(w$work_id[w$strict]),
         papers_strict_region = n_distinct(w$work_id[w$strict & w$any_in_region]))
}

lines <- c(list(all = prof),
           set_names(map(c("main", "Chemicals", "C10M lubricants"), \(l) filter(prof, report_line == l)),
                     paste("line:", c("main", "Chemicals", "C10M lubricants"))),
           map(split(prof, factor(prof$tech_label, unique(prof$tech_label[order(prof$tech_id)]))), identity))
out <- imap_dfr(lines, \(p, n) bind_rows(
  count_line(filter(p, tier == "core")) |> mutate(line = n, tier = "core", .before = 1),
  count_line(p) |> mutate(line = n, tier = "broad", .before = 1)))
# a line without CPC items has no patents measure, a line without topics has no papers measure
out <- out |>
  mutate(across(c(pat_region, pat_us, lq), \(x) replace(x, cpc_items == 0, NA)),
         across(starts_with("papers"), \(x) replace(x, topics == 0, NA)))
write_csv(out, here("data", "processed", "profile_v4_lines.csv"))
print(out, n = Inf, width = Inf)
