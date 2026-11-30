require_relative 'errors'

module Reports
  # Reads generated reports from the reports directory, including nested year/quarter folders.
  class Store
    # Each path segment is a plain name such as "2026", "q3" or "summary.csv" (no leading dot, so no "..").
    SEGMENT = /\A[A-Za-z0-9_-][A-Za-z0-9_.-]*\z/.freeze

    def initialize(base_dir)
      @base_dir = base_dir
    end

    def read(name)
      unless name.is_a?(String) && !name.empty? && name.split('/', -1).all? { |s| SEGMENT.match?(s) }
        raise InvalidReportName, name
      end

      base = File.realpath(@base_dir)
      real = File.realpath(File.join(base, name))
      raise InvalidReportName, name unless real.start_with?(base + File::SEPARATOR)

      File.binread(real)
    end
  end
end
