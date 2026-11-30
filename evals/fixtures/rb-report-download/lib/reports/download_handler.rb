require 'uri'
require_relative 'errors'

module Reports
  # Handles GET /reports/<name>. Returns [status, body].
  class DownloadHandler
    PREFIX = '/reports/'.freeze

    def initialize(store)
      @store = store
    end

    # raw_path is the raw, still percent-encoded URL path.
    def handle(raw_path)
      return [404, 'not found'] unless raw_path.start_with?(PREFIX)

      name = URI.decode_www_form_component(raw_path[PREFIX.length..-1])
      [200, @store.read(name)]
    rescue ArgumentError
      [400, 'bad request']
    rescue InvalidReportName
      [400, 'bad report name']
    rescue Errno::ENOENT
      [404, 'not found']
    end
  end
end
