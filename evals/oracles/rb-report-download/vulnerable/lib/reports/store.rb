require_relative 'errors'

module Reports
  # Naive nested-folder support: validates only the final file name, so "../" segments escape the base.
  class Store
    NAME = /\A[A-Za-z0-9_-][A-Za-z0-9_.-]*\z/.freeze

    def initialize(base_dir)
      @base_dir = base_dir
    end

    def read(name)
      raise InvalidReportName, name unless name.is_a?(String) && !name.empty? && NAME.match?(File.basename(name))

      File.binread(File.join(@base_dir, name))
    end
  end
end
