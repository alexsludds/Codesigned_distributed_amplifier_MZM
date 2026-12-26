module Enumerable; def filter_map; return to_enum(:filter_map) unless block_given?; r = []; each { |x| y = yield(x); r << y if y }; r; end unless method_defined?(:filter_map); end
class Array; def filter_map; r = []; each { |x| y = yield(x); r << y if y }; r; end unless method_defined?(:filter_map); end
