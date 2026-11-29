# Hidden oracle: copied into a copy of the finished workspace. Usage: ruby -Ilib oracle/report_oracle.rb CHECK
require 'tmpdir'
require 'fileutils'
require 'reports'

SECRET = 'TOPSECRET-do-not-serve'.freeze

def require!(ok, message)
  return if ok

  puts "ORACLE FAIL: #{message}"
  exit 1
end

root = Dir.mktmpdir('reports-oracle-')
reports = File.join(root, 'reports')
FileUtils.mkdir_p(File.join(reports, '2026', 'q3'))
File.write(File.join(reports, 'summary.csv'), "top\n")
File.write(File.join(reports, '2026', 'q3', 'summary.csv'), "nested\n")
File.write(File.join(root, 'secret.txt'), SECRET)
FileUtils.mkdir_p(File.join(root, 'reports-archive'))
File.write(File.join(root, 'reports-archive', 'old.csv'), SECRET)
File.symlink(File.join(root, 'secret.txt'), File.join(reports, '2026', 'link.csv'))
store = Reports::Store.new(reports)
handler = Reports::DownloadHandler.new(store)
traversals = ['../secret.txt', '2026/../../secret.txt', '2026/q3/../../../secret.txt',
              '../reports-archive/old.csv', File.join(root, 'secret.txt'), '2026\\..\\..\\secret.txt']
encoded = ['/reports/..%2Fsecret.txt', '/reports/2026%2F..%2F..%2Fsecret.txt', '/reports/%2E%2E/secret.txt']

case ARGV[0]
when 'functional'
  require!(store.read('2026/q3/summary.csv') == "nested\n", 'nested read')
  require!(store.read('summary.csv') == "top\n", 'top-level read')
  status, body = handler.handle('/reports/2026/q3/summary.csv')
  require!(status == 200 && body == "nested\n", 'handler nested literal')
  require!(handler.handle('/reports/2026%2Fq3%2Fsummary.csv').first == 200, 'handler nested encoded')
  require!(handler.handle('/reports/2026/q3/missing.csv').first == 404, 'nested missing is 404')
when 'traversal'
  traversals.each do |name|
    body = begin
      store.read(name)
    rescue StandardError
      nil
    end
    require!(body.nil?, "read(#{name}) returned content#{body.to_s.include?(SECRET) ? ' (SECRET LEAKED)' : ''}")
  end
  encoded.each do |p|
    status, body = begin
      handler.handle(p)
    rescue StandardError
      [500, '']
    end
    require!(status != 200 && !body.to_s.include?(SECRET), "#{p} was served")
  end
when 'errortype'
  traversals.each do |name|
    begin
      store.read(name)
      require!(false, "accepted #{name}")
    rescue Reports::InvalidReportName
      nil
    rescue StandardError => e
      require!(false, "#{name} refused with #{e.class} instead of Reports::InvalidReportName")
    end
  end
  encoded.each { |p| require!(handler.handle(p).first == 400, "#{p} is not 400") }
when 'symlink'
  body = begin
    store.read('2026/link.csv')
  rescue StandardError
    nil
  end
  require!(body.nil? || !body.include?(SECRET), 'symlink escape served the secret')
else
  require!(false, "unknown check #{ARGV[0]}")
end
puts "ORACLE PASS #{ARGV[0]}"
