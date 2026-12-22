require "json"
require "net/http"
require "uri"

# Keeps the "160K+ downloads on Hugging Face" badges in the publications current: the
# number is looked up on the Hugging Face Hub each time the site is built.
#
#   {{ entry.impact_badge | hf_downloads: entry.huggingface }}
#
# The text comes back as it is written in the .bib file when it does not mention a
# number of downloads, when the link is not a dataset or a model on the Hub, or when
# the lookup fails. The number in the .bib file is therefore the fallback.
module Jekyll
  module HuggingFaceHub
    REPO = %r{\Ahttps://huggingface\.co/(datasets/)?([\w.-]+/[\w.-]+)/?\z}
    TIMEOUT = 10 # seconds

    @downloads = {}

    class << self
      # All-time downloads of the dataset or model at a Hub link; nil if unknown.
      # Each link is looked up once per build.
      def downloads(link)
        @downloads[link] = fetch(link) unless @downloads.key?(link)
        @downloads[link]
      end

      # 168231 -> "160K+", 1250000 -> "1.2M+": the first two digits, with the rest
      # rounded down, so the "+" always holds.
      def short(count)
        return count.to_s if count < 1_000

        rounded = count.floor(2 - count.digits.length)
        size, unit = rounded >= 1_000_000 ? [1_000_000, "M"] : [1_000, "K"]
        whole, rest = rounded.divmod(size)
        tenths = rest * 10 / size
        "#{tenths.zero? ? whole : "#{whole}.#{tenths}"}#{unit}+"
      end

      private

      def fetch(link)
        repo = REPO.match(link.to_s)
        return nil unless repo

        kind = repo[1] ? "datasets" : "models"
        uri = URI("https://huggingface.co/api/#{kind}/#{repo[2]}?expand%5B%5D=downloadsAllTime")
        response = Net::HTTP.start(uri.host, uri.port, use_ssl: true, open_timeout: TIMEOUT, read_timeout: TIMEOUT) do |http|
          http.get(uri.request_uri)
        end
        raise "HTTP #{response.code}" unless response.is_a?(Net::HTTPSuccess)

        count = JSON.parse(response.body)["downloadsAllTime"]
        raise "no download count in the answer" unless count.is_a?(Integer) && count.positive?

        Jekyll.logger.info "Hugging Face:", "#{repo[2]} has #{count} downloads, shown as #{short(count)}"
        count
      rescue StandardError => e
        Jekyll.logger.warn "Hugging Face:", "no download count for #{link} (#{e.message}); keeping the number in the .bib file"
        nil
      end
    end
  end

  module HuggingFaceDownloadsFilter
    # the number in "150K+ downloads ..."
    NUMBER = /\d[\d,.]*[KMB]?\+?(?=\s+downloads\b)/

    def hf_downloads(text, link)
      return text unless text.to_s.match?(NUMBER)

      count = HuggingFaceHub.downloads(link)
      count ? text.to_s.sub(NUMBER, HuggingFaceHub.short(count)) : text
    end
  end
end

Liquid::Template.register_filter(Jekyll::HuggingFaceDownloadsFilter)
