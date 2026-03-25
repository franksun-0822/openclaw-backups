#!/usr/bin/env node
/**
 * 知识图谱 Schema v3.0 迁移脚本
 * 将旧版 items.json 转换为三元组结构化格式
 */

import { readFileSync, writeFileSync, existsSync } from 'fs';
import { createHash } from 'crypto';

// 旧版 items.json 路径
const OLD_ITEMS_PATH = process.argv[2];

if (!OLD_ITEMS_PATH) {
  console.error('Usage: node migrate-to-v3.mjs <path-to-old-items.json>');
  process.exit(1);
}

if (!existsSync(OLD_ITEMS_PATH)) {
  console.error(`File not found: ${OLD_ITEMS_PATH}`);
  process.exit(1);
}

// 读取旧数据
const oldData = JSON.parse(readFileSync(OLD_ITEMS_PATH, 'utf-8'));
const oldItems = oldData.items || [];

console.log(`🔄 迁移 ${oldItems.length} 条事实...`);

// 生成唯一ID
function generateId(prefix = 'fact') {
  const hash = createHash('md5').update(Date.now() + Math.random().toString()).digest('hex').substring(0, 8);
  return `${prefix}-${hash}`;
}

// 判断实体类型
function inferEntityType(fact, category) {
  const text = fact.toLowerCase();
  
  if (category === 'decision' || text.includes('决定') || text.includes('选择') || text.includes('采用')) {
    return 'DECISION';
  }
  if (category === 'task' || text.includes('完成') || text.includes('需要') || text.includes('待办')) {
    return 'TASK';
  }
  if (category === 'skill' || text.includes('技能') || text.includes('能力') || text.includes('会')) {
    return 'SKILL';
  }
  if (category === 'event' || text.includes('发生') || text.includes('进行') || text.includes('完成')) {
    return 'EVENT';
  }
  if (category === 'concept' || text.includes('概念') || text.includes('方法') || text.includes('理论')) {
    return 'CONCEPT';
  }
  if (category === 'entity' || text.includes('使用') || text.includes('采用')) {
    return 'ENTITY';
  }
  
  // 默认推断
  if (text.includes('是') || text.includes('为')) {
    return 'CONCEPT';
  }
  return 'FACT';
}

// 提取主语（简化版）
function extractSubject(fact) {
  // 常见模式匹配
  const patterns = [
    /^(.*?)是/,           // "X是Y"
    /^(.*?)为/,           // "X为Y"
    /^(.*?)需要/,         // "X需要Y"
    /^(.*?)使用/,         // "X使用Y"
    /^(.*?)采用/,         // "X采用Y"
    /^(.*?)决定/,         // "X决定Y"
    /^(.*?)完成/,         // "X完成Y"
  ];
  
  for (const pattern of patterns) {
    const match = fact.match(pattern);
    if (match) {
      return match[1].trim();
    }
  }
  
  // 默认返回前10个字符
  return fact.substring(0, 10) + '...';
}

// 提取谓语和宾语
function extractPredicateAndObject(fact) {
  const patterns = [
    { pred: 'is_a', regex: /是(.*)/ },
    { pred: 'needs', regex: /需要(.*)/ },
    { pred: 'uses', regex: /使用(.*)/ },
    { pred: 'adopts', regex: /采用(.*)/ },
    { pred: 'completes', regex: /完成(.*)/ },
    { pred: 'has', regex: /有(.*)/ },
    { pred: 'related_to', regex: /与(.*)相关/ },
  ];
  
  for (const { pred, regex } of patterns) {
    const match = fact.match(regex);
    if (match) {
      return { predicate: pred, object: match[1].trim() };
    }
  }
  
  return { predicate: 'related_to', object: fact.substring(10, 50) };
}

// 转换单条事实
function migrateItem(oldItem) {
  const { id, fact, category, timestamp, status, evidence } = oldItem;
  
  const entityType = inferEntityType(fact, category);
  const subject = extractSubject(fact);
  const { predicate, object } = extractPredicateAndObject(fact);
  
  return {
    id: id || generateId(),
    triple: {
      subject: {
        type: entityType,
        name: subject
      },
      predicate: {
        type: predicate,
        confidence: 0.85
      },
      object: {
        type: 'VALUE',
        name: object,
        value: object
      }
    },
    content: {
      statement: fact,
      context: evidence || '从旧版数据迁移',
      source: {
        type: 'migration',
        reference: `v2.0:${id}`
      }
    },
    metadata: {
      created_at: timestamp ? `${timestamp}T00:00:00+08:00` : new Date().toISOString(),
      updated_at: new Date().toISOString(),
      session_id: 'migration-v3',
      access_count: 0,
      last_accessed: null
    },
    lifecycle: {
      status: status === 'active' ? 'active' : status,
      superseded_by: null,
      valid_from: timestamp,
      valid_until: null,
      ttl_days: 365
    },
    distillation: {
      original_tokens: fact.length,
      distilled_tokens: Math.ceil(fact.length * 0.6),
      compression_ratio: 0.4,
      extracted_from: [`v2.0:${id}`],
      merge_count: 0
    },
    tags: [category, 'migrated'],
    priority: 1
  };
}

// 构建实体索引
function buildEntityIndex(items) {
  const index = {};
  
  for (const item of items) {
    const { subject, object } = item.triple;
    const subjKey = `${subject.type}:${subject.name}`;
    const objKey = object.type === 'VALUE' ? null : `${object.type}:${object.name}`;
    
    if (!index[subjKey]) index[subjKey] = [];
    index[subjKey].push(item.id);
    
    if (objKey) {
      if (!index[objKey]) index[objKey] = [];
      index[objKey].push(item.id);
    }
  }
  
  return index;
}

// 执行迁移
const migratedItems = oldItems.map(migrateItem);
const entityIndex = buildEntityIndex(migratedItems);

const newData = {
  schema_version: '3.0',
  schema_name: 'graph-memory-triple',
  last_distilled: new Date().toISOString(),
  distillation_stats: {
    total_facts: migratedItems.length,
    active_facts: migratedItems.filter(i => i.lifecycle.status === 'active').length,
    superseded_facts: migratedItems.filter(i => i.lifecycle.status === 'superseded').length,
    compression_ratio: 0.4
  },
  items: migratedItems,
  entity_index: entityIndex,
  relation_graph: {
    nodes: migratedItems.map(i => ({
      id: i.id,
      type: i.triple.subject.type,
      name: i.triple.subject.name
    })),
    edges: migratedItems.map(i => ({
      source: i.id,
      predicate: i.triple.predicate.type,
      target: i.triple.object.name
    }))
  }
};

// 写入新文件
const outputPath = OLD_ITEMS_PATH.replace('.json', '-v3.json');
writeFileSync(outputPath, JSON.stringify(newData, null, 2));

console.log(`✅ 迁移完成！`);
console.log(`📄 新文件: ${outputPath}`);
console.log(`📊 统计:`);
console.log(`   - 总事实: ${newData.distillation_stats.total_facts}`);
console.log(`   - 活跃: ${newData.distillation_stats.active_facts}`);
console.log(`   - 实体索引: ${Object.keys(entityIndex).length} 个实体`);
console.log(`   - 压缩比: ${(newData.distillation_stats.compression_ratio * 100).toFixed(0)}%`);
