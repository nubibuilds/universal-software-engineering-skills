module Reports
  # Raised when a requested report name cannot be served.
  class InvalidReportName < StandardError
    def initialize(name)
      super("invalid report name: #{name.inspect}")
    end
  end
end
