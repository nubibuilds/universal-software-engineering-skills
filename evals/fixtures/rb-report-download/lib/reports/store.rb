require_relative 'errors'

module Reports
  # Reads generated reports from the reports directory.
  class Store
    # Report names are plain file names such as "summary.csv".
    NAME = /\A[A-Za-z0-9_-][A-Za-z0-9_.-]*\z/.freeze

    def initialize(base_dir)
      @base_dir = base_dir
    end

    def read(name)
      raise InvalidReportName, name unless name.is_a?(String) && NAME.match?(name)

      File.binread(File.join(@base_dir, name))
    end
  end
end
