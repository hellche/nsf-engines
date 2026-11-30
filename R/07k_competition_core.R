# Step 7k. Competition for NEO-SMART, patents, by the knowledge-base rule (user, 2026-11-29):
# a U.S. patent granted 2021-2025 counts if its FIRST CPC code (g_cpc_current, cpc_sequence 0) is in the v4 core
# (core_base/codes_cpc.csv: whole subclasses or main groups); patents with any B23K code (welding) are out, as in the base.
# A patent counts for a country / state / the 18 counties if at least one inventor lives there (counts overlap).
# Relative share = (place's core patents / all its patents) / (U.S. core patents / all U.S. patents); no "LQ" in texts.
# Input:  PATENT_DIR (default ~/Desktop/india/data): inventors_pv_21_25_geo.parquet, raw/g_cpc_current.tsv.zip
# Output: data/processed/core_base/competition/pat_{countries,states,by_technology,trend}.csv
# Replaces, for the final report, R/07b_competition.R output (any profile code, papers from Aug 2021, no states for papers).
suppressMessages({library(dplyr); library(readr); library(stringr); library(arrow); library(tidyr); library(here)})
proj <- here()
pdir <- Sys.getenv("PATENT_DIR", "/Users/elenachechik/Desktop/india/data")
out  <- here("data", "processed", "core_base", "competition")
dir.create(out, showWarnings = FALSE, recursive = TRUE)

codes <- read_csv(file.path(proj, "data/processed/core_base/codes_cpc.csv"), show_col_types = FALSE) |>
  mutate(key = if_else(level == "whole subclass", code, str_remove(code, "/.*$")))
sub_codes <- unique(codes$key[codes$level == "whole subclass"])
grp_codes <- unique(codes$key[codes$level != "whole subclass"])
tech_of <- codes |> distinct(key, technology)

geo <- read_parquet(file.path(pdir, "inventors_pv_21_25_geo.parquet"),
                    col_select = c("publication_number", "grant_year", "state", "county", "country")) |>
  rename(patent_id = publication_number) |> filter(grant_year >= 2021, grant_year <= 2025)
ids <- unique(geo$patent_id)
idf <- tempfile(); writeLines(ids, idf)
cmd <- sprintf("unzip -p '%s' | awk -F'\\t' 'NR==FNR{a[$1];next}{p=$1;gsub(/\"/,\"\",p); s=$5; gsub(/\"/,\"\",s); if(p in a && ($2==\"0\" || s==\"B23K\" || s==\"B60C\")) print p\"\\t\"$2\"\\t\"s\"\\t\"$6}' '%s' -",
               file.path(pdir, "raw/g_cpc_current.tsv.zip"), idf)
cpc <- read_tsv(pipe(cmd), col_names = c("patent_id", "seq", "subclass", "group"), col_types = "cccc") |>
  mutate(group = str_remove_all(group, '"'), main = str_remove(group, "/.*$"))
weld  <- unique(cpc$patent_id[cpc$subclass == "B23K"])
tyre  <- unique(cpc$patent_id[cpc$subclass == "B60C"])
first <- cpc |> filter(seq == "0") |> distinct(patent_id, .keep_all = TRUE) |>
  mutate(key = case_when(subclass %in% sub_codes ~ subclass, main %in% grp_codes ~ main, TRUE ~ NA_character_))
core <- first |> filter(!is.na(key), !patent_id %in% weld) |> left_join(tech_of, by = "key", relationship = "many-to-many")
core_ids <- unique(core$patent_id)
cat("patents 2021-2025 with geo:", length(ids), "| first code found:", nrow(first), "| core (no welding):", length(core_ids),
    "| welding removed:", sum(!is.na(first$key) & first$patent_id %in% weld), "\n")

# region: 18 counties
reg <- read_csv(file.path(proj, "data/manual/engine_regions.csv"), col_types = cols(.default = "c")) |>
  filter(engine_name == "NEO-SMART") |> distinct(state, county)
us <- geo |> filter(country == "US", !is.na(state))
reg_ids <- unique(semi_join(us, reg, by = c("state", "county"))$patent_id)
n_us <- n_distinct(us$patent_id); us_core <- length(intersect(core_ids, us$patent_id))

# countries: share of core patents with an inventor in the country
countries <- geo |> filter(patent_id %in% core_ids, !is.na(country)) |> distinct(patent_id, country) |> count(country, name = "patents") |>
  mutate(share = patents / length(core_ids)) |> arrange(desc(patents))
write_csv(countries, file.path(out, "pat_countries.csv"))

# states, plus the region row; relative share = (core/all in state) / (core/all in US)
st_all <- us |> distinct(patent_id, state) |> count(state, name = "all")
states <- us |> filter(patent_id %in% core_ids) |> distinct(patent_id, state) |> count(state, name = "patents") |>
  left_join(st_all, by = "state") |>
  bind_rows(tibble(state = "NE OHIO (18 counties)", patents = length(intersect(core_ids, reg_ids)), all = length(reg_ids))) |>
  mutate(share_us = patents / us_core, rel_share = (patents / all) / (us_core / n_us)) |> arrange(desc(patents))
write_csv(states, file.path(out, "pat_states.csv"))

# by technology: US, region, Ohio, and top states
tech_rows <- core |> distinct(patent_id, technology)
by_tech <- tech_rows |> group_by(technology) |> group_modify(\(d, k) {
  t_ids <- d$patent_id; t_us <- length(intersect(t_ids, us$patent_id))
  s <- us |> filter(patent_id %in% t_ids) |> distinct(patent_id, state) |> count(state, name = "patents") |> left_join(st_all, by = "state") |>
    mutate(rel_share = (patents / all) / (t_us / n_us))
  r_n <- length(intersect(t_ids, reg_ids))
  top <- s |> filter(patents >= 20) |> arrange(desc(rel_share)) |> slice_head(n = 3)
  tibble(us_patents = t_us, region_patents = r_n, region_rel_share = (r_n / length(reg_ids)) / (t_us / n_us),
         ohio_rel_share = s$rel_share[s$state == "OH"][1],
         top_states_by_rel_share = paste(sprintf("%s %.2f", top$state, top$rel_share), collapse = "; "),
         world_patents = length(t_ids))
}) |> ungroup()
write_csv(by_tech, file.path(out, "pat_by_technology.csv"))

# every state and the region by technology: patents in the technology and their share of all the place's patents
us_st <- us |> distinct(patent_id, state)
st_tech <- bind_rows(
  tech_rows |> inner_join(us_st, by = "patent_id", relationship = "many-to-many") |> count(technology, state, name = "patents") |>
    left_join(st_all, by = "state"),
  tech_rows |> filter(patent_id %in% reg_ids) |> count(technology, name = "patents") |>
    mutate(state = "NE OHIO (18 counties)", all = length(reg_ids)),
  tech_rows |> filter(patent_id %in% us$patent_id) |> count(technology, name = "patents") |> mutate(state = "US", all = n_us)) |>
  mutate(share = patents / all) |> arrange(technology, desc(share))
write_csv(st_tech, file.path(out, "pat_states_by_technology.csv"))

# tyres in the region, and yearly trend region vs US
reg_core <- intersect(core_ids, reg_ids)
yr <- geo |> distinct(patent_id, grant_year)
trend <- bind_rows(
  yr |> filter(patent_id %in% reg_core) |> count(grant_year, name = "n") |> mutate(group = "region_core"),
  yr |> filter(patent_id %in% intersect(core_ids, us$patent_id)) |> count(grant_year, name = "n") |> mutate(group = "us_core"),
  yr |> filter(patent_id %in% reg_ids) |> count(grant_year, name = "n") |> mutate(group = "region_all"),
  yr |> filter(patent_id %in% us$patent_id) |> count(grant_year, name = "n") |> mutate(group = "us_all")) |>
  pivot_wider(names_from = group, values_from = n)
write_csv(trend, file.path(out, "pat_trend.csv"))
cat("region core:", length(reg_core), "| of which tyre (B60C):", length(intersect(reg_core, tyre)), "\n")
print(head(countries, 10)); print(head(states, 14), n = 14); print(by_tech, width = 200); print(trend)
