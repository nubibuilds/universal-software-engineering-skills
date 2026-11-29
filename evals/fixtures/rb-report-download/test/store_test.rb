require 'minitest/autorun'
require 'tmpdir'
require 'fileutils'
require 'reports'

class StoreTest < Minitest::Test
  def setup
    @root = Dir.mktmpdir('reports-test-')
    FileUtils.mkdir_p(File.join(@root, 'reports'))
    File.write(File.join(@root, 'reports', 'summary.csv'), "month,total\n")
    @store = Reports::Store.new(File.join(@root, 'reports'))
    @handler = Reports::DownloadHandler.new(@store)
  end

  def teardown
    FileUtils.remove_entry(@root)
  end

  def test_reads_a_top_level_report
    assert_equal "month,total\n", @store.read('summary.csv')
  end

  def test_rejects_names_it_cannot_serve
    assert_raises(Reports::InvalidReportName) { @store.read('') }
    assert_raises(Reports::InvalidReportName) { @store.read('.env') }
  end

  def test_handler_maps_results_to_status_codes
    assert_equal 200, @handler.handle('/reports/summary.csv').first
    assert_equal 404, @handler.handle('/reports/missing.csv').first
    assert_equal 400, @handler.handle('/reports/.env').first
    assert_equal 404, @handler.handle('/other').first
  end
end
