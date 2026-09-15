args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 3) {
  stop("Usage: Rscript daily_activity.R INPUT_TIMESTAMPS OUTPUT_CSV OUTPUT_PNG")
}

input_file <- args[1]
output_csv <- args[2]
output_png <- args[3]

ts_raw <- readLines(input_file, warn = FALSE, encoding = "UTF-8")
ts_clean <- trimws(ts_raw)
ts_clean <- gsub('^"|"$', '', ts_clean)
ts_clean <- gsub('\\s+', ' ', ts_clean)

# Remove platform-dependent timezone abbreviations such as PDT/UTC before parsing.
ts_nonz <- sub(' [A-Z]{3,4} ', ' ', ts_clean)

old_loc <- Sys.getlocale("LC_TIME")
on.exit(Sys.setlocale("LC_TIME", old_loc), add = TRUE)
Sys.setlocale("LC_TIME", "C")

ts_parsed <- as.POSIXct(ts_nonz, format = "%a %b %d %H:%M:%S %Y", tz = "UTC")
missing <- is.na(ts_parsed)
if (any(missing)) {
  ts_parsed[missing] <- as.POSIXct(
    ts_nonz[missing],
    format = "%a %b %e %H:%M:%S %Y",
    tz = "UTC"
  )
}
ts_parsed <- ts_parsed[!is.na(ts_parsed)]

if (length(ts_parsed) == 0) {
  stop("No timestamps could be parsed")
}

day <- as.Date(ts_parsed)
daily_tab <- as.data.frame(base::table(day), stringsAsFactors = FALSE)
names(daily_tab) <- c("Date", "Count")
daily_tab$Date <- as.Date(daily_tab$Date)
daily_tab$Count <- as.integer(daily_tab$Count)
write.csv(daily_tab, output_csv, row.names = FALSE)

png(output_png, width = 1400, height = 720, res = 140)
op <- par(mar = c(8, 4, 3, 1))
barplot(
  height = daily_tab$Count,
  names.arg = format(daily_tab$Date, "%Y-%m-%d"),
  las = 2,
  cex.names = 0.62,
  xlab = "Date",
  ylab = "Tweet count",
  main = "Australia mentions — daily tweet counts"
)
par(op)
dev.off()

peak <- daily_tab[which.max(daily_tab$Count), ]
cat(sprintf("parsed=%d\n", length(ts_parsed)))
cat(sprintf("peak_date=%s\n", peak$Date))
cat(sprintf("peak_count=%d\n", peak$Count))
