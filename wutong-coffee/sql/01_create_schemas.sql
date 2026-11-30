-- 梧桐咖啡经营库
-- Database: wutong_coffee

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS org;
CREATE SCHEMA IF NOT EXISTS member;
CREATE SCHEMA IF NOT EXISTS catalog;
CREATE SCHEMA IF NOT EXISTS trade;
CREATE SCHEMA IF NOT EXISTS supply;
CREATE SCHEMA IF NOT EXISTS channel;

COMMENT ON SCHEMA org IS '组织域：品牌、城市、门店、员工与班次';
COMMENT ON SCHEMA member IS '会员域：会员、等级、储值账户、储值流水、积分与优惠券';
COMMENT ON SCHEMA catalog IS '商品域：原料、饮品、规格与配方';
COMMENT ON SCHEMA trade IS '交易域：订单、明细、支付与退款';
COMMENT ON SCHEMA supply IS '供应域：门店库存、进货与损耗';
COMMENT ON SCHEMA channel IS '外卖渠道域：平台、平台门店与抽佣结算';
