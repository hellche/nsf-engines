# Step 7e. Core base of NEO-SMART: papers and patents that (1) are linked to the Engine by its partners or people and
# (2) are mainly about its technologies (profile v4, tier core)
#
# Papers:  a work of a regional knowledge-producer partner, primary topic in the core, article / review /
#          conference paper / book chapter, up to 2025. Mark leading_researcher: at least one author is a leading researcher = an author at a
#          regional partner with >= MIN_WORKS such works.
# Patents: owned by a partner (06b matching + data/manual/assignee_aliases.csv), an inventor in the Engine's counties,
#          a CPC code in the core; in_base = the FIRST CPC code (g_cpc_current, cpc_sequence 0) is in the core.
# link_type (strongest): 1 NSF award person, 2 team, 3 leading researcher of a partner, 4 partner organisation.
#          The award people and the team have no qualifying work or patent (checked below), so 3 and 4 remain.
# flag_tyres: code B60C, or owner Bridgestone / Goodyear. flag_welding: code B23K, or owner Lincoln Electric. Tyres are only marked; welding patents are taken out of the base (in_base = FALSE) since 2026-11-29.
#
# Input:  profile_v4_core/patents_engine.csv, data/raw/openalex_works/inst_neo-smart__v4_core.json, tech_profile_v4.csv,
#         partners.csv, people_roles_evidence.csv, works_people.csv, assignee_aliases.csv, PATENT_DIR
# Output: data/processed/core_base/{papers,patents,researchers,patents_c10m}.csv (C10M: a line apart, not in in_base)

library(dplyr)
library(tidyr)
library(stringr)
library(purrr)
library(readr)
library(here)
library(arrow)

N <- "NEO-SMART"; MIN_WORKS <- 5
patent_dir <- Sys.getenv("PATENT_DIR", "/Users/elenachechik/Desktop/india/patent/data")
rd <- \(f) read_csv(here("data", "processed", f), show_col_types = FALSE)
out <- here("data", "processed", "core_base"); dir.create(out, showWarnings = FALSE)

prof <- rd("tech_profile_v4.csv") |> filter(engine_name == N, tier == "core") |> mutate(code = str_remove(item_id, "/.*$"))
topics <- prof |> filter(kind == "oa") |> group_by(item_id) |> summarise(technologies = paste(unique(tech_label), collapse = "; "), topic = first(item_title))
sub_codes <- prof$code[prof$level == "subclass"]; grp_codes <- prof$code[prof$level == "group"]
tech_of <- prof |> filter(kind == "cpc") |> group_by(code) |> summarise(technologies = paste(unique(tech_label), collapse = "; "))

# ---- Papers -------------------------------------------------------------------------------------------
regional <- c(I58956616 = "Case Western Reserve University", I149910238 = "Kent State University",
              I110152177 = "University of Akron", I102607778 = "Cleveland State University",
              I2799786008 = "NASA Glenn Research Center", I161203489 = "Youngstown State University", I180539885 = "Walsh University")
stopifnot(all(names(regional) %in% rd("partners.csv")$oa_institution[rd("partners.csv")$engine_name == N]))
`%||%` <- function(x, y) if (is.null(x) || length(x) == 0) y else x
id <- \(x) str_remove(x %||% NA_character_, "https://openalex.org/")
raw <- jsonlite::read_json(here("data", "raw", "openalex_works", "inst_neo-smart__v4_core.json"), simplifyVector = FALSE)
keep <- keep(raw, \(w) (w$type %||% "") %in% c("article", "review", "conference-paper", "book-chapter") &&
               (w$publication_year %||% 9999) <= 2025 && id(w$primary_topic$id) %in% topics$item_id)
papers <- map_dfr(keep, \(w) tibble(work_id = id(w$id), doi = w$doi %||% NA_character_, title = w$display_name %||% NA_character_,
  year = w$publication_year, type = w$type, cited_by = w$cited_by_count %||% NA_integer_, topic_id = id(w$primary_topic$id)))
authors <- map_dfr(keep, \(w) map_dfr(w$authorships %||% list(), \(a) {
  o <- intersect(map_chr(a$institutions %||% list(), \(i) id(i$id)), names(regional))
  if (!length(o)) return(NULL)
  tibble(work_id = id(w$id), author_id = id(a$author$id), name = a$author$display_name %||% NA_character_, partner = unname(regional[o]))
})) |> filter(!is.na(author_id))
res <- authors |> group_by(author_id) |> summarise(name = first(name), partners = paste(unique(partner), collapse = "; "),
  works = n_distinct(work_id), .groups = "drop") |> filter(works >= MIN_WORKS) |> arrange(desc(works))
tw <- papers |> inner_join(topics, by = c(topic_id = "item_id"))
main_tech <- authors |> distinct(author_id, work_id) |> inner_join(tw |> select(work_id, technologies), by = "work_id") |>
  count(author_id, technologies, sort = TRUE) |> group_by(author_id) |> slice_head(n = 1) |> ungroup() |> select(author_id, main_technology = technologies)
res <- res |> left_join(main_tech, by = "author_id")
by_work <- authors |> group_by(work_id) |> summarise(partners = paste(unique(partner), collapse = "; "),
  leading_researchers = paste(unique(name[author_id %in% res$author_id]), collapse = "; "), .groups = "drop")
papers <- tw |> inner_join(by_work, by = "work_id") |>
  mutate(in_base = TRUE, leading_researcher = leading_researchers != "",   # a mark, not a condition (user, 2026-11-29)
         link_type = if_else(leading_researcher, 3L, 4L)) |>
  relocate(in_base, link_type, .before = 1) |> arrange(desc(leading_researcher), desc(year), title)
write_csv(papers, file.path(out, "papers.csv")); write_csv(res, file.path(out, "researchers.csv"))

# links 1 and 2: do the people of the award and the team have a qualifying paper or patent?
wp <- read_csv(here("data", "processed", "profile_v4_core", "works_people.csv"), show_col_types = FALSE) |> filter(engine_name == N, primary_topic %in% .env$topics$item_id, year <= 2025)

# ---- Patents ------------------------------------------------------------------------------------------
norm_org <- function(x) x |> stringi::stri_trans_general("Latin-ASCII") |> str_to_lower() |>
  str_replace_all("&", " and ") |> str_replace_all("[^a-z0-9 ]", " ") |>
  str_remove_all("\\b(the|inc|incorporated|corp|corporation|company|co|llc|l l c|ltd|limited|lp|plc|llp)\\b") |> str_squish()
pe <- read_csv(here("data", "processed", "profile_v4_core", "patents_engine.csv"), col_types = cols(patent_id = "c", .default = col_guess())) |>
  filter(engine_name == N, region_tech)
alias <- read_csv(here("data", "manual", "assignee_aliases.csv"), show_col_types = FALSE) |> filter(engine_name == N) |>
  mutate(assignee_key = norm_org(assignee_key)) |> distinct(assignee_key, alias_partner = partner)
al <- pe |> select(patent_id, assignees) |> separate_longer_delim(assignees, ";") |> mutate(k = norm_org(assignees)) |>
  inner_join(alias, by = c(k = "assignee_key")) |> group_by(patent_id) |> summarise(alias_partner = paste(unique(alias_partner), collapse = "; "))
clean <- function(x) map_chr(str_split(x, ";\\s*"), \(p) paste(setdiff(unique(recode(p[!is.na(p) & p != ""], "The Lubrizol Corporation" = "Lubrizol Corporation")), "NEO-SMART"), collapse = "; "))
pat <- pe |> left_join(al, by = "patent_id") |> mutate(partners = clean(paste(coalesce(partner_matched, ""), coalesce(alias_partner, ""), sep = "; ")),
  via_alias = !partner_assignee & !is.na(alias_partner)) |> filter(partners != "")
ids <- tempfile(); writeLines(pat$patent_id, ids)
tsv <- system(sprintf("unzip -p '%s' | awk -F'\\t' 'NR==FNR{a[$1];next}{p=$1;gsub(/\"/,\"\",p); if(FNR==1||p in a)print}' '%s' -",
                      file.path(patent_dir, "raw", "g_cpc_current.tsv.zip"), ids), intern = TRUE)
cpc <- read_tsv(I(tsv), col_types = cols(.default = "c")) |> mutate(cpc_main = str_remove(cpc_group, "/.*$"), seq = as.integer(cpc_sequence))
first_code <- cpc |> filter(seq == 0) |> distinct(patent_id, .keep_all = TRUE) |>
  mutate(in_core = cpc_subclass %in% sub_codes | cpc_main %in% grp_codes, key = if_else(cpc_subclass %in% sub_codes, cpc_subclass, cpc_main)) |>
  left_join(tech_of, by = c(key = "code")) |> transmute(patent_id, first_code = cpc_group, first_in_core = in_core, first_type = cpc_type, technologies)
has <- \(s) unique(cpc$patent_id[cpc$cpc_subclass == s])
titles <- bind_rows(
  map_dfr(2024:2025, \(y) read_parquet(file.path(patent_dir, sprintf("patents_%d_full_slim.parquet", y)), col_select = c("patent_number", "title")) |>
            filter(patent_number %in% pat$patent_id) |> rename(patent_id = patent_number)),
  map_dfr(2021:2023, \(y) read_csv(file.path(patent_dir, "2021_23", sprintf("patents_%d_labeled.zip", y)), col_select = c("publication_number", "title"),
            col_types = cols(.default = "c")) |> filter(publication_number %in% pat$patent_id) |> rename(patent_id = publication_number))) |> distinct(patent_id, .keep_all = TRUE)
patents <- pat |> left_join(first_code, by = "patent_id") |> left_join(titles, by = "patent_id") |>
  transmute(in_base = coalesce(first_in_core, FALSE), link_type = 4L, patent_id, title, grant_year, assignees, partners, via_alias,
            first_code, first_type, technologies, cpc_matched,
            flag_tyres = patent_id %in% has("B60C") | str_detect(partners, "Bridgestone|Goodyear"),
            flag_welding = patent_id %in% has("B23K") | str_detect(partners, "Lincoln Electric"),
            code_found = !is.na(first_code)) |>
  mutate(in_base = in_base & !flag_welding) |>     # welding is out of the base (user, 2026-11-29): see data/manual/core_base_precision_check.csv
  arrange(desc(in_base), desc(grant_year), title)
write_csv(patents, file.path(out, "patents.csv"))

# ---- C10M (lubricants): a separate line, not part of in_base ----------------------------------------------
# first CPC code C10M, owned by a partner (or an alias), an inventor in the counties; from all partner patents, since C10M is not in the core
pb <- read_csv(here("data", "processed", "profile_v4_broad", "patents_engine.csv"), col_types = cols(patent_id = "c", .default = col_guess())) |>
  filter(engine_name == N, coalesce(invented_in_region, FALSE))
alb <- pb |> select(patent_id, assignees) |> separate_longer_delim(assignees, ";") |> mutate(k = norm_org(assignees)) |>
  inner_join(alias, by = c(k = "assignee_key")) |> group_by(patent_id) |> summarise(alias_partner = paste(unique(alias_partner), collapse = "; "))
pb <- pb |> left_join(alb, by = "patent_id") |> filter(partner_assignee | !is.na(alias_partner)) |>
  mutate(partners = clean(paste(coalesce(partner_matched, ""), coalesce(alias_partner, ""), sep = "; ")))
writeLines(pb$patent_id, ids)
fc <- system(sprintf("unzip -p '%s' | awk -F'\\t' 'NR==FNR{a[$1];next}{p=$1;gsub(/\"/,\"\",p); if(FNR==1||((p in a)&&$2+0==0))print}' '%s' -",
                     file.path(patent_dir, "raw", "g_cpc_current.tsv.zip"), ids), intern = TRUE)
c10m <- read_tsv(I(fc), col_types = cols(.default = "c")) |> filter(cpc_sequence == "0", cpc_subclass == "C10M") |>
  distinct(patent_id, .keep_all = TRUE) |> transmute(patent_id, first_code = cpc_group) |>
  inner_join(pb |> select(patent_id, grant_year, assignees, partners), by = "patent_id")
stopifnot(!any(c10m$patent_id %in% patents$patent_id[patents$in_base]))
write_csv(c10m, file.path(out, "patents_c10m.csv"))
cat("C10M line:", nrow(c10m), "\n")

cat("award/team people: papers with primary core topic", nrow(wp), "| patents", sum(pe$team_inventor), "\n")
cat("papers", nrow(papers), "base", sum(papers$in_base), "| researchers", nrow(res), "\n")
cat("patents", nrow(patents), "base", sum(patents$in_base), "| via alias", sum(patents$via_alias), "base via alias", sum(patents$via_alias & patents$in_base), "| no first code", sum(!patents$code_found), "no title", sum(is.na(patents$title)), "\n")
